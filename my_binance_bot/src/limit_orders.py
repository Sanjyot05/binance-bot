# src/limit_orders.py
"""
Place a LIMIT order on Binance USDT-M Futures testnet.
Usage example:
python src/cli.py limit BTCUSDT BUY 0.001 53000
"""

import logging
from decimal import Decimal, InvalidOperation
from api_client import BinanceFuturesClient

logger = logging.getLogger("bot")

def validate_price(p):
    try:
        pd = Decimal(str(p))
        if pd <= 0:
            raise ValueError("Price must be > 0")
        return str(pd)
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Invalid price: {p}") from e

def validate_quantity(q):
    try:
        qd = Decimal(str(q))
        if qd <= 0:
            raise ValueError("Quantity must be > 0")
        return float(qd)
    except (InvalidOperation, ValueError) as e:
        raise ValueError(f"Invalid quantity: {q}") from e

def place_limit_order(client: BinanceFuturesClient, symbol: str, side: str, quantity, price, timeInForce="GTC"):
    symbol = symbol.upper()
    side = side.upper()
    if side not in ("BUY", "SELL"):
        raise ValueError("side must be BUY or SELL")
    qty = validate_quantity(quantity)
    pr = validate_price(price)
    logger.info("Placing LIMIT order: %s %s %s @ %s", symbol, side, qty, pr)
    resp = client.place_order(symbol=symbol, side=side, type_="LIMIT", quantity=qty,
                              price=pr, timeInForce=timeInForce)
    logger.info("Order response: %s", resp)
    return resp
