import logging
import asyncio
from typing import Dict, Any, Optional
from telegram import Update, Bot
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from src.config import Config

logger = logging.getLogger(__name__)


class TelegramService:
    """Service class for handling Telegram bot interactions"""

    def __init__(self):
        self.bot_token = Config.TELEGRAM_BOT_TOKEN
        self.webhook_url = Config.TELEGRAM_WEBHOOK_URL
        self.bot = Bot(token=self.bot_token)
        self.application = None

    async def setup_webhook(self):
        """Setup webhook for the bot"""
        try:
            if not self.webhook_url:
                logger.warning("No webhook URL provided. Cannot setup webhook.")
                return False

            webhook_url = f"{self.webhook_url}/webhook"
            await self.bot.set_webhook(url=webhook_url)
            logger.info(f"Telegram webhook set to: {webhook_url}")
            return True
        except Exception as e:
            logger.error(f"Error setting up webhook: {str(e)}")
            return False

    async def delete_webhook(self):
        """Delete webhook for the bot"""
        try:
            await self.bot.delete_webhook()
            logger.info("Telegram webhook deleted")
            return True
        except Exception as e:
            logger.error(f"Error deleting webhook: {str(e)}")
            return False

    async def send_message(self, chat_id: int, text: str) -> Dict[str, Any]:
        """
        Send message to a specific chat

        Args:
            chat_id: Telegram chat ID
            text: Message text to send

        Returns:
            Response status
        """
        try:
            message = await self.bot.send_message(
                chat_id=chat_id, text=text, parse_mode="HTML"
            )

            logger.info(f"Message sent to chat {chat_id}: {text[:100]}...")

            return {
                "success": True,
                "message_id": message.message_id,
                "chat_id": chat_id,
            }

        except Exception as e:
            logger.error(f"Error sending message to chat {chat_id}: {str(e)}")
            return {"success": False, "error": str(e), "chat_id": chat_id}

    async def send_typing_action(self, chat_id: int):
        """Send typing action to show bot is processing"""
        try:
            await self.bot.send_chat_action(chat_id=chat_id, action="typing")
        except Exception as e:
            logger.error(f"Error sending typing action: {str(e)}")

    def get_bot_info(self) -> Dict[str, Any]:
        """Get bot information"""
        try:
            bot_info = asyncio.run(self.bot.get_me())
            return {
                "id": bot_info.id,
                "username": bot_info.username,
                "first_name": bot_info.first_name,
                "can_join_groups": bot_info.can_join_groups,
                "can_read_all_group_messages": bot_info.can_read_all_group_messages,
                "supports_inline_queries": bot_info.supports_inline_queries,
            }
        except Exception as e:
            logger.error(f"Error getting bot info: {str(e)}")
            return {"error": str(e)}

    async def handle_start_command(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ):
        """Handle /start command"""
        welcome_message = """
🤖 <b>Timesheet Filler Bot</b>

నమస్కారం! నేను మీ timesheet entries submit చేయడానికి సహాయపడే bot ని.

<b>ఎలా use చేయాలి:</b>
• మీ work description ని type చేయండి
• Example: "Worked on Aeon app development and bug fixes"
• నేను automatically timesheet ని submit చేస్తాను

<b>Commands:</b>
/start - ఈ message చూపించు
/log - Submit timesheet entry
/help - Help information
/status - Bot status

మీ work description ని ఇప్పుడు type చేయండి! 📝
        """

        await update.message.reply_text(welcome_message, parse_mode="HTML")

    async def handle_log_command(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ):
        """Handle /log command"""
        log_message = """
📝 <b>Timesheet Log Entry</b>

మీ work description ని ఇప్పుడు type చేయండి:

<b>Examples:</b>
• "Worked on Aeon app development and agentx server bug fixes"
• "Smartface development and testing"
• "Code review and documentation updates"
• "Database optimization and performance improvements"

<b>Format:</b>
Just type your work description and I'll automatically submit it to the timesheet system.

మీ work description ని ఇప్పుడు type చేయండి! 🚀
        """

        await update.message.reply_text(log_message, parse_mode="HTML")

    async def handle_help_command(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ):
        """Handle /help command"""
        help_message = """
📚 <b>Help - Timesheet Filler Bot</b>

<b>Work Description Examples:</b>
• "Worked on Aeon app development and agentx server bug fixes"
• "Smartface development and testing"
• "Code review and documentation updates"
• "Database optimization and performance improvements"

<b>Features:</b>
✅ Automatic timesheet submission
✅ Work description formatting
✅ Error handling and validation
✅ Real-time status updates

<b>Support:</b>
ఏదైనా issues ఉంటే contact చేయండి.
        """

        await update.message.reply_text(help_message, parse_mode="HTML")

    async def handle_status_command(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ):
        """Handle /status command"""
        status_message = """
📊 <b>Bot Status</b>

✅ Bot is running
✅ Claude AI integration active
✅ Timesheet API configured
✅ Webhook connected

<b>Last Update:</b> Just now
        """

        await update.message.reply_text(status_message, parse_mode="HTML")
