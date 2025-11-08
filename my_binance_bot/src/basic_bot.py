# basic_bot.py

import logging
import time
import os
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

# ======================
# 1. Load environment variables
# ======================
load_dotenv()

API_KEY = os.getenv("BINANCE_API_KEY")
API_SECRET = os.getenv("BINANCE_API_SECRET")
TESTNET = True  # Use True for Binance Futures Testnet
LOG_FILE = "bot.log"

# ======================
# 2. Configure logging
# ======================
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# ======================
# 3. Basic Trading Bot Class
# ======================
class BasicBot:
    def __init__(self, api_key=None, api_secret=None, testnet=True):
        self.api_key = api_key or API_KEY
        self.api_secret = api_secret or API_SECRET
        self.testnet = testnet

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API key/secret not provided. Set env vars BINANCE_API_KEY and BINANCE_API_SECRET "
                "or pass them to BasicBot(api_key, api_secret)."
            )

        # Create Binance Futures client
        self.client = Client(self.api_key, self.api_secret, testnet=self.testnet)
        self.client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"

        logger.info("Initialized BasicBot (testnet=%s)", testnet)

    # ======================
    # Place Market Order
    # ======================
    def place_market_order(self, symbol: str, side: str, quantity: float, reduce_only=False):
        """Place a futures market order. side is 'BUY' or 'SELL'."""
        side = side.upper()
        if side not in ("BUY", "SELL"):
            raise ValueError("side must be BUY or SELL")

        try:
            logger.info("Placing market order: symbol=%s side=%s qty=%s", symbol, side, quantity)
            response = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity,
                reduceOnly=reduce_only
            )
            logger.info("Market order response: %s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as e:
            logger.exception("Error placing market order: %s", e)
            raise

    # ======================
    # Place Limit Order
    # ======================
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float,
                          time_in_force='GTC', reduce_only=False):
        """Place a futures limit order."""
        side = side.upper()
        if side not in ("BUY", "SELL"):
            raise ValueError("side must be BUY or SELL")

        try:
            logger.info("Placing limit order: symbol=%s side=%s qty=%s price=%s",
                        symbol, side, quantity, price)
            response = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=str(price),
                reduceOnly=reduce_only
            )
            logger.info("Limit order response: %s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as e:
            logger.exception("Error placing limit order: %s", e)
            raise

    # ======================
    # Get Order Status
    # ======================
    def get_order_status(self, symbol: str, orderId: int):
        """Get order status by order ID."""
        try:
            resp = self.client.futures_get_order(symbol=symbol, orderId=orderId)
            logger.info("Order status: %s", resp)
            return resp
        except Exception as e:
            logger.exception("Error fetching order status: %s", e)
            raise
