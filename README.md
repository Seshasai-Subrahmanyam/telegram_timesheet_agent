# Timesheet Filler Telegram Bot

ఒక Telegram bot ని python-telegram-bot library, FastAPI server, మరియు Langchain Claude integration తో develop చేసిన Python application. ఈ bot users ని timesheet entries submit చేయడానికి సహాయపడుతుంది.

## Features

- ✅ Telegram Bot API integration
- ✅ FastAPI server with webhook support
- ✅ Langchain Claude AI integration
- ✅ Timesheet API integration
- ✅ Automatic work description parsing and submission
- ✅ Error handling and logging
- ✅ Health check endpoints
- ✅ Bot commands (/start, /log, /help, /status)

## Project Structure

```
timesheet_filler/
├── src/
│   ├── __init__.py
│   ├── app.py                 # Main FastAPI application
│   ├── config.py              # Configuration management
│   └── services/
│       ├── __init__.py
│       └── timesheet_service.py  # Timesheet API service
├── requirements.txt           # Python dependencies
├── .env                      # Environment variables (create this)
└── README.md                 # This file
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

`.env` file ని create చేసి ఈ variables ని add చేయండి:

```env
# Telegram Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
# Required: For webhook mode
TELEGRAM_WEBHOOK_URL=https://your-domain.com

# Anthropic/Claude Configuration
ANTHROPIC_API_KEY=your_anthropic_api_key



# Default values for timesheet
DEFAULT_PROJECT_ID=78
DEFAULT_EMPLOYEE_ID=108
DEFAULT_TYPE_OF_LOG=2
DEFAULT_OOO_REASON_ID=0
```

### 3. Run the Application

```bash
# Development mode
python src/app.py

# Or using uvicorn directly
uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### Health Check
- `GET /` - Basic health check
- `GET /health` - Detailed health check with service status

### Webhook
- `POST /webhook` - Telegram webhook endpoint
- `POST /setup-telegram-webhook` - Setup Telegram webhook
- `POST /delete-telegram-webhook` - Delete Telegram webhook
- `GET /telegram-bot-info` - Get bot information

### Testing
- `POST /test-timesheet` - Test timesheet submission
- `POST /submit-timesheet` - Direct timesheet submission API

## Telegram Bot Setup

1. Telegram లో @BotFather ని contact చేయండి
2. `/newbot` command ని use చేసి bot ని create చేయండి
3. Bot token ని copy చేసి .env file లో add చేయండి
4. Webhook URL ని setup చేయండి: `https://your-domain.com/webhook`

## Usage Flow

1. **User sends message** to Telegram bot
2. **Telegram webhook** receives the message
3. **Claude AI** processes the message and extracts work description
4. **Timesheet API** ని call చేసి entry submit చేస్తుంది
5. **Response** ని Telegram ద్వారా user కి send చేస్తుంది

### Bot Commands

- `/start` - Welcome message and instructions
- `/log` - Submit timesheet entry (main command)
- `/help` - Help information and examples
- `/status` - Bot status and configuration

### Example Messages

```
User: "Worked on Aeon app development and agentx server bug fixes"
Bot: ✅ Timesheet submitted successfully!

📝 Work Description: Worked on Aeon app development and agentx server bug fixes
📅 Date: 16-07-2025
⏰ Duration: 540 minutes

API Response: {...}
```

### Bot Commands Example

```
User: /start
Bot: 🤖 Timesheet Filler Bot

నమస్కారం! నేను మీ timesheet entries submit చేయడానికి సహాయపడే bot ని.

ఎలా use చేయాలి:
• మీ work description ని type చేయండి
• Example: "Worked on Aeon app development and bug fixes"
• నేను automatically timesheet ని submit చేస్తాను

Commands:
/start - ఈ message చూపించు
/log - Submit timesheet entry
/help - Help information
/status - Bot status

మీ work description ని ఇప్పుడు type చేయండి! 📝

User: /log
Bot: 📝 Timesheet Log Entry

మీ work description ని ఇప్పుడు type చేయండి:

Examples:
• "Worked on Aeon app development and agentx server bug fixes"
• "Smartface development and testing"
• "Code review and documentation updates"
• "Database optimization and performance improvements"

Format:
Just type your work description and I'll automatically submit it to the timesheet system.

మీ work description ని ఇప్పుడు type చేయండి! 🚀
```

## Error Handling

- Invalid work descriptions
- API connection errors
- Authentication failures
- Network timeouts

## Logging

Application comprehensive logging ని provide చేస్తుంది:
- Request/response logging
- Error tracking
- API call details
- Performance metrics

## Development

### Adding New Features

1. `src/services/` directory లో new services add చేయండి
2. `src/config.py` లో new configuration options add చేయండి
3. `src/app.py` లో new endpoints add చేయండి

### Testing

```bash
# Test timesheet submission
curl -X POST "http://localhost:8000/test-timesheet"

# Test direct submission
curl -X POST "http://localhost:8000/submit-timesheet" \
  -H "Content-Type: application/json" \
  -d '{"work_description": "Testing API endpoint"}'
```

## Troubleshooting

### Common Issues

1. **Configuration Errors**: Check `.env` file and required variables
2. **API Connection**: Verify timesheet API URL and cookie
3. **Telegram Webhook**: Ensure webhook URL is accessible and HTTPS
4. **Claude API**: Verify API key and model access
5. **Bot Token**: Verify Telegram bot token is correct

### Logs

Application logs ని check చేయడానికి:
```bash
tail -f logs/app.log
```

## Security Considerations

- Environment variables ని secure చేయండి
- API keys ని expose చేయవద్దు
- HTTPS ని production లో use చేయండి
- Rate limiting implement చేయండి

## License

MIT License

## Support

Issues మరియు questions కోసం GitHub repository ని use చేయండి. 