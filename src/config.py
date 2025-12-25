import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv("./src/envs/.env")


class Config:
    """Configuration class for the application"""

    # Telegram Configuration
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_WEBHOOK_URL = os.getenv("TELEGRAM_WEBHOOK_URL")

    # Anthropic/Claude Configuration
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    CLAUDE_MODEL = "claude-sonnet-4-20250514"

    # Timesheet API Configuration
    TIMESHEET_API_URL = os.getenv(
        "TIMESHEET_API_URL", "https://mis.qi.iq/trueidhr/web/od/log"
    )
    TIMESHEET_COOKIE = os.getenv("TIMESHEET_COOKIE")

    # Default values for timesheet
    DEFAULT_PROJECT_ID = os.getenv("DEFAULT_PROJECT_ID", "78")
    DEFAULT_EMPLOYEE_ID = os.getenv("DEFAULT_EMPLOYEE_ID", "108")
    DEFAULT_TYPE_OF_LOG = os.getenv("DEFAULT_TYPE_OF_LOG", "2")
    DEFAULT_OOO_REASON_ID = os.getenv("DEFAULT_OOO_REASON_ID", "0")
    DEFAULT_TOTAL_MINS = 540  # 9 hours

    # Server Configuration
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "9000"))

    @classmethod
    def validate_config(cls):
        """Validate that all required configuration is present"""
        required_vars = [
            "TELEGRAM_BOT_TOKEN",
            "ANTHROPIC_API_KEY",
            "TIMESHEET_COOKIE",
        ]

        missing_vars = []
        for var in required_vars:
            if not getattr(cls, var):
                missing_vars.append(var)

        if missing_vars:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_vars)}"
            )

        # Check if webhook URL is provided
        if not cls.TELEGRAM_WEBHOOK_URL:
            print("⚠️  TELEGRAM_WEBHOOK_URL not provided. Webhook URL is required.")

        return True
