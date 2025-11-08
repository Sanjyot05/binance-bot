# src/advanced/oco.py
"""
Simulated OCO for Futures testnet:
Because Binance Futures doesn't provide spot-style OCO endpoints, this script
simulates OCO by placing two orders: a TAKE_PROFIT (LIMIT) and a STOP_MARKET (STOP),
and polling to cancel the other when one executes.

Usage example:
python src/cli.py oco BTCUSDT BUY 0.001 60000 50000
 -> place take-profit at 60000 and stop at 50000 for a BUY
"""

import time
import logging
from api_client import BinanceFuturesClient

logger = logging.getLogger("bot")

POLL_INTERVAL = 2.0  # seconds

def simulated_oco(client: BinanceFuturesClient, symbol: str, side: str, quantity: float,
                  take_profit_price: float, stop_price: float):
    side = side.upper()
    symbol = symbol.upper()
    if side not in ("BUY", "SELL"):
        raise ValueError("side must be BUY or SELL")
    # Decide stop side/type for futures: for simplicity use STOP_MARKET + TAKE_PROFIT_LIMIT
    # Note: futures endpoints support stopPrice and closePosition etc.
    # place two orders:
    # 1) Take profit (LIMIT)
    tp_side = "SELL" if side == "BUY" else "BUY"
    stop_side = "SELL" if side == "BUY" else "BUY"

    logger.info("Placing TAKE_PROFIT LIMIT at %s", take_profit_price)
    tp = client.place_order(symbol=symbol, side=tp_side, type_="TAKE_PROFIT_LIMIT",
                            quantity=quantity, price=str(take_profit_price),
                            timeInForce="GTC", stopPrice=str(take_profit_price))
    logger.info("TP response: %s", tp)

    logger.info("Placing STOP_MARKET at %s", stop_price)
    stop = client.place_order(symbol=symbol, side=stop_side, type_="STOP_MARKET",
                              quantity=quantity, stopPrice=str(stop_price))
    logger.info("STOP response: %s", stop)

    tp_id = tp.get("orderId")
    stop_id = stop.get("orderId")

    # Poll orders; if one becomes FILLED, cancel the other
    while True:
        time.sleep(POLL_INTERVAL)
        try:
            status_tp = client.get_order(symbol=symbol, orderId=tp_id)
            status_stop = client.get_order(symbol=symbol, orderId=stop_id)
            s_tp = status_tp.get("status")
            s_stop = status_stop.get("status")
            logger.debug("TP status: %s STOP status: %s", s_tp, s_stop)
            if s_tp == "FILLED" and s_stop not in ("CANCELED", "FILLED"):
                logger.info("TP filled: canceling STOP order %s", stop_id)
                client.cancel_order(symbol=symbol, orderId=stop_id)
                return {"won": "tp", "tp": status_tp, "stop": status_stop}
            if s_stop == "FILLED" and s_tp not in ("CANCELED", "FILLED"):
                logger.info("STOP filled: canceling TP order %s", tp_id)
                client.cancel_order(symbol=symbol, orderId=tp_id)
                return {"won": "stop", "tp": status_tp, "stop": status_stop}
            # keep polling
        except Exception as e:
            logger.exception("Polling error: %s", e)
            time.sleep(1)
