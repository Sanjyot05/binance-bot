# bot_config.py
import os

# Read API keys from environment variables for safety.
API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")

# Set testnet True so python-binance uses test endpoints
TESTNET = True

# Logging file
LOG_FILE = os.getenv("BOT_LOG_FILE", "../bot.log")
