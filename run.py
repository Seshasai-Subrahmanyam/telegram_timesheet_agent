#!/usr/bin/env python3
"""
Run script for Timesheet Filler WhatsApp Bot
"""

import os
import sys
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv("./src/envs/.env")


def main():
    """Start the FastAPI application"""
    print("🚀 Starting Timesheet Filler WhatsApp Bot...")

    # Check if required environment variables are set
    required_vars = [
        "TELEGRAM_BOT_TOKEN",
        "ANTHROPIC_API_KEY",
        "TIMESHEET_COOKIE",
    ]

    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please create a .env file with the required variables")
        sys.exit(1)

    print("✅ Environment variables loaded successfully")

    # Start the server
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "9000"))

    print(f"🌐 Server will be available at: http://{host}:{port}")

    # Check if webhook URL is provided
    webhook_url = os.getenv("TELEGRAM_WEBHOOK_URL")
    if webhook_url:
        print(f"📱 Telegram webhook URL: {webhook_url}/webhook")
        print("🔗 Webhook mode enabled")
    else:
        print("⚠️  TELEGRAM_WEBHOOK_URL not provided")
        print("🔗 Please set TELEGRAM_WEBHOOK_URL in your .env file")

    print("📖 API documentation: http://localhost:9000/docs")
    print("\nPress Ctrl+C to stop the server")

    uvicorn.run("src.app:app", host=host, port=port, reload=True, log_level="info")


if __name__ == "__main__":
    main()
