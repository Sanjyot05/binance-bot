# src/cli.py
"""
CLI for the simplified trading bot.
Examples:
  python src/cli.py market BTCUSDT BUY 0.001
  python src/cli.py limit BTCUSDT SELL 0.001 55000
  python src/cli.py oco BTCUSDT BUY 0.001 60000 50000
"""

import argparse
import logging
import os
import sys
from api_client import BinanceFuturesClient
import market_orders
import limit_orders
from advanced import oco as oco_module

# Setup file logging
LOGFILE = os.path.join(os.getcwd(), "bot.log")
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s %(message)s",
                    handlers=[
                        logging.FileHandler(LOGFILE),
                        logging.StreamHandler(sys.stdout),
                    ])
logger = logging.getLogger("bot")

def load_keys_from_env():
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        raise EnvironmentError("Please set BINANCE_API_KEY and BINANCE_API_SECRET environment variables.")
    return api_key, api_secret

def main():
    parser = argparse.ArgumentParser(description="Simplified Binance Futures Trading Bot CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_market = subparsers.add_parser("market", help="Place market order")
    p_market.add_argument("symbol")
    p_market.add_argument("side", choices=["BUY", "SELL"])
    p_market.add_argument("quantity", type=float)

    p_limit = subparsers.add_parser("limit", help="Place limit order")
    p_limit.add_argument("symbol")
    p_limit.add_argument("side", choices=["BUY", "SELL"])
    p_limit.add_argument("quantity", type=float)
    p_limit.add_argument("price", type=float)

    p_oco = subparsers.add_parser("oco", help="Simulated OCO (takeprofit + stop)")
    p_oco.add_argument("symbol")
    p_oco.add_argument("side", choices=["BUY", "SELL"])
    p_oco.add_argument("quantity", type=float)
    p_oco.add_argument("take_profit_price", type=float)
    p_oco.add_argument("stop_price", type=float)

    args = parser.parse_args()

    try:
        api_key, api_secret = load_keys_from_env()
        client = BinanceFuturesClient(api_key, api_secret)
    except Exception as e:
        logger.exception("API key load failed: %s", e)
        return

    try:
        if args.command == "market":
            out = market_orders.place_market_order(client, args.symbol, args.side, args.quantity)
            print("MARKET ORDER RESULT:", out)
        elif args.command == "limit":
            out = limit_orders.place_limit_order(client, args.symbol, args.side, args.quantity, args.price)
            print("LIMIT ORDER RESULT:", out)
        elif args.command == "oco":
            out = oco_module.simulated_oco(client, args.symbol, args.side, args.quantity,
                                           args.take_profit_price, args.stop_price)
            print("OCO RESULT:", out)
    except Exception as e:
        logger.exception("Operation failed: %s", e)
        print("Error:", e)

if __name__ == "__main__":
    main()
