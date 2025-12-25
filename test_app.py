#!/usr/bin/env python3
"""
Test script for Timesheet Filler WhatsApp Bot
"""

import os
import sys
import requests
import json
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

# Load environment variables
load_dotenv("./src/envs/.env")


def test_configuration():
    """Test if all required environment variables are set"""
    print("🔧 Testing configuration...")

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
        print("Please check your .env file")
        return False
    else:
        print("✅ All required environment variables are set")
        return True


def test_server_health():
    """Test if the server is running and healthy"""
    print("\n🏥 Testing server health...")

    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running and healthy")
            return True
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the server first:")
        print("   python src/app.py")
        return False
    except Exception as e:
        print(f"❌ Error testing server: {str(e)}")
        return False


def test_timesheet_api():
    """Test timesheet API endpoint"""
    print("\n📝 Testing timesheet API...")

    try:
        response = requests.post("http://localhost:8000/test-timesheet", timeout=10)

        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ Timesheet API test successful")
                return True
            else:
                print(f"❌ Timesheet API test failed: {result.get('message')}")
                return False
        else:
            print(f"❌ Timesheet API returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing timesheet API: {str(e)}")
        return False


def test_claude_integration():
    """Test Claude AI integration"""
    print("\n🤖 Testing Claude AI integration...")

    try:
        from src.config import Config
        from langchain_anthropic import ChatAnthropic

        llm = ChatAnthropic(
            anthropic_api_key=Config.ANTHROPIC_API_KEY,
            model=Config.CLAUDE_MODEL
        )

        response = llm("Hello, this is a test message.")
        if response:
            print("✅ Claude AI integration working")
            return True
        else:
            print("❌ Claude AI returned empty response")
            return False
    except Exception as e:
        print(f"❌ Error testing Claude AI: {str(e)}")
        return False


def test_telegram_integration():
    """Test Telegram bot integration"""
    print("\n📱 Testing Telegram bot integration...")

    try:
        from src.config import Config
        from src.services.telegram_service import TelegramService

        telegram_service = TelegramService()
        bot_info = telegram_service.get_bot_info()

        if "error" not in bot_info:
            print("✅ Telegram bot integration working")
            print(f"   Bot username: @{bot_info.get('username', 'N/A')}")
            return True
        else:
            print(f"❌ Telegram bot error: {bot_info['error']}")
            return False
    except Exception as e:
        print(f"❌ Error testing Telegram bot: {str(e)}")
        return False


def main():
    """Run all tests"""
    print("🧪 Timesheet Filler WhatsApp Bot - Test Suite")
    print("=" * 50)

    tests = [
        test_configuration,
        test_server_health,
        test_timesheet_api,
        test_claude_integration,
        test_telegram_integration,
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")

    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Your application is ready to use.")
    else:
        print("⚠️  Some tests failed. Please check the configuration and try again.")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
