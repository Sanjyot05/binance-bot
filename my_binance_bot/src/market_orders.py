# src/market_orders.py
"""
Place a MARKET order on Binance USDT-M Futures testnet.
Usage example:
python src/cli.py market BTCUSDT BUY 0.001
"""

import logging
from decimal import Decimal, InvalidOperation
from api_client import BinanceFuturesClient

logger = logging.getLogger("bot")

def validate_quantity(q):
    try:
        qd = Decimal(str(q))
        if qd <= 0:
            raise ValueError("Quantity must be > 0")
        return float(qd)
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Invalid quantity: {q}") from e

def place_market_order(client: BinanceFuturesClient, symbol: str, side: str, quantity):
    symbol = symbol.upper()
    side = side.upper()
    if side not in ("BUY", "SELL"):
        raise ValueError("side must be BUY or SELL")
    qty = validate_quantity(quantity)
    logger.info("Placing MARKET order: %s %s %s", symbol, side, qty)
    resp = client.place_order(symbol=symbol, side=side, type_="MARKET", quantity=qty)
    logger.info("Order response: %s", resp)
    return resp
