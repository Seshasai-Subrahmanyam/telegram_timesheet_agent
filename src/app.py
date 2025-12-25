import os
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from dotenv import load_dotenv

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from langchain_anthropic import ChatAnthropic
from langchain.tools import Tool
from langchain.agents import initialize_agent, AgentType

from src.config import Config
from src.services.timesheet_service import TimesheetService
from src.services.telegram_service import TelegramService

# Load environment variables
load_dotenv("./src/envs/.env")

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Validate configuration
try:
    Config.validate_config()
    logger.info("Configuration validated successfully")
except ValueError as e:
    logger.error(f"Configuration error: {e}")
    raise

app = FastAPI(
    title="Timesheet Filler Telegram Bot",
    description="A Telegram bot that helps users submit timesheet entries using Claude AI",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
timesheet_service = TimesheetService()
telegram_service = TelegramService()

# Initialize Claude LLM
llm = ChatAnthropic(
    anthropic_api_key=Config.ANTHROPIC_API_KEY, model=Config.CLAUDE_MODEL
)


def create_timesheet_tool():
    """Create Langchain tool for timesheet submission"""

    def submit_timesheet_tool(action_input: str) -> str:
        """
        Submit work description to timesheet API.

        Args:
            action_input: String containing work description and optionally date/time info.
                        Can be single line or multiple lines separated by newlines.
                        Format: "work_description" or "work_description\ndate\nfrom_time\nto_time"

        Examples:
            - "Worked on Aeon app development"
            - "Worked on bug fixes\ntoday\nmorning\nevening"
            - "Development work\n18-07-2025\n10:00\n18:00"
        """
        try:
            # Parse the action_input to extract parameters
            lines = action_input.strip().split("\n")

            if len(lines) >= 4:
                # Format: work_description\ndate\nfrom_time\nto_time
                work_desc, date_str, from_t, to_t = lines[:4]
            elif len(lines) == 3:
                # Format: work_description\nfrom_time\nto_time (use today as date)
                work_desc, from_t, to_t = lines
                date_str = "today"
            elif len(lines) == 2:
                # Format: work_description\ndate (use morning to evening)
                work_desc, date_str = lines
                from_t, to_t = "morning", "evening"
            else:
                # Format: work_description only (use defaults)
                work_desc = lines[0]
                date_str, from_t, to_t = "today", "morning", "evening"

            # Clean up the parameters
            work_desc = work_desc.strip()
            date_str = date_str.strip()
            from_t = from_t.strip()
            to_t = to_t.strip()

            logger.info(
                f"Parsed parameters: work_desc='{work_desc}', date='{date_str}', from_time='{from_t}', to_time='{to_t}'"
            )

            # Validate work description
            validation = timesheet_service.validate_work_description(work_desc)
            if not validation["valid"]:
                return f"❌ {validation['message']}"

            # Format work description
            formatted_description = timesheet_service.format_work_description(work_desc)

            # Parse date to DD-MM-YYYY format for API
            api_date = timesheet_service.parse_date(date_str)

            # Calculate total minutes using from_time and to_time
            total_mins = timesheet_service.get_total_mins(from_t, to_t)

            # Submit to timesheet API
            result = timesheet_service.submit_timesheet(
                formatted_description, total_mins=total_mins, on_duty_date=api_date
            )

            if result["success"]:
                return f"""✅ Timesheet submitted successfully!

📝 Work Description: {formatted_description}
📅 Date: {result['submitted_data']['onDutyDate']}
⏰ Duration: {result['submitted_data']['totalMins']} minutes

API Response: {json.dumps(result['data'], indent=2)}"""
            else:
                return f"❌ Failed to submit timesheet: {result['message']}"

        except Exception as e:
            logger.error(f"Error in timesheet tool: {str(e)}")
            return f"❌ Error processing timesheet: {str(e)}"

    return Tool(
        name="submit_timesheet",
        description="""Submit work description to timesheet API. 
        
        INPUT FORMAT: Single string with work description and optionally date/time info.
        Can be single line or multiple lines separated by newlines.
        
        FORMATS:
        1. "work_description" (uses defaults: today, morning, evening)
        2. "work_description\ndate" (uses defaults: morning, evening)
        3. "work_description\nfrom_time\nto_time" (uses default: today)
        4. "work_description\ndate\nfrom_time\nto_time"
        
        EXAMPLES:
        - "Worked on Aeon app development"
        - "Worked on bug fixes\ntoday\nmorning\nevening"
        - "Development work\n18-07-2025\n10:00\n18:00"
        - "Bug fixes\nyesterday\n9:30 AM\n6:30 PM"
        
        Use this tool when user provides work description with date and time information.""",
        func=submit_timesheet_tool,
    )


# Initialize Langchain agent
tools = [create_timesheet_tool()]
agent = initialize_agent(
    tools,
    llm,
    agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
    handle_parsing_errors=True,
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Timesheet Filler Telegram Bot is running!",
        "version": "1.0.0",
        "status": "healthy",
    }


@app.get("/health")
async def health_check():
    """Detailed health check endpoint"""
    try:
        # Test Claude connection
        test_response = llm("Hello")

        return {
            "status": "healthy",
            "services": {
                "claude": "connected",
                "timesheet_api": "configured",
                "telegram_bot": "configured",
            },
            "timestamp": str(datetime.now()),
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/webhook")
async def telegram_webhook(request: Request):
    """
    Telegram webhook endpoint for receiving messages
    """
    try:
        # Parse the incoming update
        update_data = await request.json()
        update = Update.de_json(update_data, telegram_service.bot)

        # Handle the update
        await handle_telegram_update(update)

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Error processing Telegram webhook: {str(e)}")
        return {"status": "error", "message": str(e)}


async def handle_telegram_update(update: Update):
    """
    Handle incoming Telegram updates
    """
    try:
        if update.message:
            chat_id = update.message.chat_id
            user_message = update.message.text

            logger.info(f"Received message from chat {chat_id}: {user_message}")

            # Handle commands
            if user_message.startswith("/"):
                await handle_telegram_command(update)
                return

            # Send typing action
            await telegram_service.send_typing_action(chat_id)

            # Process message with Claude
        prompt = f"""
        You are a helpful assistant that helps users submit timesheet entries in english or telugu or natural language through Telegram.
        
        User message: {user_message}
        
        CRITICAL INSTRUCTIONS:
        1. ALWAYS use the submit_timesheet tool with EXACTLY 4 parameters when user provides work description
        2. The submit_timesheet tool requires these 4 parameters in order:
           - work_description: Description of work done (string)
           - date: Date in DD-MM-YYYY format or "today"/"yesterday" (string)
           - from_time: Start time like "morning", "9:00", "9:30 AM" (string)
           - to_time: End time like "evening", "18:00", "6:30 PM" (string)
        
        3. CAREFULLY EXTRACT information from user message:
           - Look for work description (what they worked on)
           - Look for date (18-07-2025, today, yesterday, etc.)
           - Look for time information (10:50, 18:50, morning, evening, etc.)
           - If no date mentioned → use "today"
           - If no time mentioned → use "morning" to "evening"
        
        4. IMPORTANT: Pass parameters as separate arguments, not as a single string
        5. Examples of CORRECT tool calls (use positional arguments in order):
           - User: "Worked on Aeon app from morning to evening"
           - Tool: submit_timesheet("Worked on Aeon app", "today", "morning", "evening")
           
           - User: "Worked on bug fixes yesterday from 10:00 to 18:00"
           - Tool: submit_timesheet("Worked on bug fixes", "yesterday", "10:00", "18:00")
           
           - User: "Worked on Smartface development on 18-07-2025 from 9:30 AM to 6:30 PM"
           - Tool: submit_timesheet("Worked on Smartface development", "18-07-2025", "9:30 AM", "6:30 PM")
           
           - User: "worked on aeon app development and developed screens 18-07-2025 10:50 18:50"
           - Tool: submit_timesheet("worked on aeon app development and developed screens", "18-07-2025", "10:50", "18:50")
           
           - User: "worked on aeon app development and developed screens 18-07-2025 10:50 6:50"
           - Tool: submit_timesheet("worked on aeon app development and developed screens", "18-07-2025", "10:50", "18:50")
        
        6. If user asks for help → provide guidance without using tools
        7. Always respond in a friendly and professional manner
        """

        # Get response from Claude agent
        response = agent.run(prompt)

        logger.info(f"Claude response: {response}")

        # Send response back to Telegram
        await telegram_service.send_message(chat_id, response)

    except Exception as e:
        logger.error(f"Error handling Telegram update: {str(e)}")
        if update.message:
            error_message = "Sorry, I encountered an error processing your request. Please try again."
            await telegram_service.send_message(update.message.chat_id, error_message)


async def handle_telegram_command(update: Update):
    """
    Handle Telegram bot commands
    """
    try:
        command = update.message.text.lower().split()[0]

        if command == "/start":
            await telegram_service.handle_start_command(update, None)
        elif command == "/log":
            await telegram_service.handle_log_command(update, None)
        elif command == "/help":
            await telegram_service.handle_help_command(update, None)
        elif command == "/status":
            await telegram_service.handle_status_command(update, None)
        else:
            # Unknown command
            await telegram_service.send_message(
                update.message.chat_id,
                "❌ Unknown command. Use /start to see available commands.",
            )

    except Exception as e:
        logger.error(f"Error handling command: {str(e)}")
        await telegram_service.send_message(
            update.message.chat_id, "❌ Error processing command. Please try again."
        )


@app.post("/setup-telegram-webhook")
async def setup_telegram_webhook():
    """Setup Telegram webhook"""
    try:
        success = await telegram_service.setup_webhook()
        if success:
            return {
                "status": "success",
                "message": "Telegram webhook setup successfully",
            }
        else:
            return {
                "status": "warning",
                "message": "Webhook setup failed. Bot will use polling mode.",
            }
    except Exception as e:
        logger.error(f"Error setting up webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/delete-telegram-webhook")
async def delete_telegram_webhook():
    """Delete Telegram webhook"""
    try:
        success = await telegram_service.delete_webhook()
        if success:
            return {
                "status": "success",
                "message": "Telegram webhook deleted successfully",
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to delete webhook")
    except Exception as e:
        logger.error(f"Error deleting webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/telegram-bot-info")
async def get_telegram_bot_info():
    """Get Telegram bot information"""
    try:
        bot_info = telegram_service.get_bot_info()
        return bot_info
    except Exception as e:
        logger.error(f"Error getting bot info: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/test-timesheet")
async def test_timesheet():
    """Test endpoint for timesheet submission"""
    try:
        test_description = "Testing timesheet submission from API endpoint"
        current_date = datetime.now().strftime("%d-%m-%Y")
        total_mins = Config.DEFAULT_TOTAL_MINS
        result = timesheet_service.submit_timesheet(
            test_description, total_mins, current_date
        )
        return result
    except Exception as e:
        logger.error(f"Test timesheet error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/submit-timesheet")
async def submit_timesheet_api(
    work_description: str, on_duty_date: str, total_mins: int
):
    """Direct API endpoint for timesheet submission"""
    try:
        # Validate input
        validation = timesheet_service.validate_work_description(work_description)
        if not validation["valid"]:
            raise HTTPException(status_code=400, detail=validation["message"])

        # Format and submit
        formatted_description = timesheet_service.format_work_description(
            work_description
        )

        result = timesheet_service.submit_timesheet(
            formatted_description, total_mins=total_mins, on_duty_date=on_duty_date
        )

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["message"])

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Submit timesheet API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    from datetime import datetime

    logger.info(f"Starting Timesheet Filler Telegram Bot at {datetime.now()}")
    uvicorn.run(app, host=Config.HOST, port=Config.PORT, log_level="info")
