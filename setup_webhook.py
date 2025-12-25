#!/usr/bin/env python3
"""
Setup script for Telegram webhook with ngrok
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv("./src/envs/.env")


def setup_webhook(ngrok_url: str):
    """Setup webhook with ngrok URL"""
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not bot_token:
        print("❌ TELEGRAM_BOT_TOKEN not found in .env file")
        return False

    # Ensure ngrok URL ends with /webhook
    if not ngrok_url.endswith("/webhook"):
        webhook_url = f"{ngrok_url}/webhook"
    else:
        webhook_url = ngrok_url

    # Setup webhook via Telegram API
    url = f"https://api.telegram.org/bot{bot_token}/setWebhook"
    data = {"url": webhook_url}

    try:
        print(f"🔗 Setting up webhook: {webhook_url}")
        response = requests.post(url, json=data)

        if response.status_code == 200:
            result = response.json()
            if result.get("ok"):
                print("✅ Webhook setup successful!")
                print(f"📱 Webhook URL: {webhook_url}")
                return True
            else:
                print(
                    f"❌ Failed to setup webhook: {result.get('description', 'Unknown error')}"
                )
                return False
        else:
            print(f"❌ HTTP error: {response.status_code}")
            print(f"Response: {response.text}")
            return False

    except Exception as e:
        print(f"❌ Error setting up webhook: {str(e)}")
        return False


def delete_webhook():
    """Delete webhook"""
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not bot_token:
        print("❌ TELEGRAM_BOT_TOKEN not found in .env file")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/deleteWebhook"

    try:
        print("🗑️  Deleting webhook...")
        response = requests.post(url)

        if response.status_code == 200:
            result = response.json()
            if result.get("ok"):
                print("✅ Webhook deleted successfully!")
                return True
            else:
                print(
                    f"❌ Failed to delete webhook: {result.get('description', 'Unknown error')}"
                )
                return False
        else:
            print(f"❌ HTTP error: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Error deleting webhook: {str(e)}")
        return False


def get_webhook_info():
    """Get current webhook information"""
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not bot_token:
        print("❌ TELEGRAM_BOT_TOKEN not found in .env file")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/getWebhookInfo"

    try:
        response = requests.get(url)

        if response.status_code == 200:
            result = response.json()
            if result.get("ok"):
                webhook_info = result["result"]
                print("📋 Webhook Information:")
                print(f"   URL: {webhook_info.get('url', 'Not set')}")
                print(
                    f"   Has custom certificate: {webhook_info.get('has_custom_certificate', False)}"
                )
                print(
                    f"   Pending update count: {webhook_info.get('pending_update_count', 0)}"
                )
                print(
                    f"   Last error date: {webhook_info.get('last_error_date', 'None')}"
                )
                print(
                    f"   Last error message: {webhook_info.get('last_error_message', 'None')}"
                )
                return True
            else:
                print(
                    f"❌ Failed to get webhook info: {result.get('description', 'Unknown error')}"
                )
                return False
        else:
            print(f"❌ HTTP error: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Error getting webhook info: {str(e)}")
        return False


def main():
    """Main function"""
    print("🔧 Telegram Webhook Setup")
    print("=" * 40)

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python setup_webhook.py <ngrok_url>  # Setup webhook")
        print("  python setup_webhook.py delete       # Delete webhook")
        print("  python setup_webhook.py info         # Get webhook info")
        print("\nExample:")
        print("  python setup_webhook.py https://fb0d1aa087a8.ngrok-free.app")
        return False

    command = sys.argv[1].lower()

    if command == "delete":
        return delete_webhook()
    elif command == "info":
        return get_webhook_info()
    else:
        # Assume it's an ngrok URL
        ngrok_url = sys.argv[1]
        return setup_webhook(ngrok_url)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
