# src/api_client.py
"""
Simple Binance USDT-M Futures signed REST helper that talks to the futures TESTNET.
Works with: https://testnet.binancefuture.com (per assignment).
"""

import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
import logging
from typing import Dict, Any

# Set testnet base URL (assignment requires this testnet base url)
BASE_URL = "https://testnet.binancefuture.com"

logger = logging.getLogger("bot")
logger.setLevel(logging.DEBUG)

def _timestamp_ms() -> int:
    return int(time.time() * 1000)

class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip(" /")
        # header used on all requests
        self._headers = {"X-MBX-APIKEY": self.api_key}

    def _sign(self, data: Dict[str, Any]) -> str:
        query_string = urlencode(data)
        signature = hmac.new(self.api_secret.encode('utf-8'),
                             query_string.encode('utf-8'),
                             hashlib.sha256).hexdigest()
        return signature

    def _send(self, method: str, path: str, params: Dict[str, Any] = None, recv_window: int = 5000):
        if params is None:
            params = {}
        # add timestamp and recvWindow (common on Binance futures)
        params.setdefault("timestamp", _timestamp_ms())
        params.setdefault("recvWindow", recv_window)
        # sign
        signature = self._sign(params)
        params["signature"] = signature
        url = f"{self.base_url}{path}"
        try:
            logger.debug("REQUEST %s %s %s", method, url, params)
            if method.upper() == "GET":
                r = requests.get(url, headers=self._headers, params=params, timeout=10)
            else:
                r = requests.post(url, headers=self._headers, params=params, timeout=10)
            logger.debug("RESPONSE %s %s", r.status_code, r.text)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            logger.exception("HTTP request failed: %s", e)
            raise

    # Place futures order (USDT-M)
    def place_order(self, symbol: str, side: str, type_: str, quantity: float = None,
                    price: float = None, timeInForce: str = None, reduceOnly: bool = False,
                    closePosition: bool = False, **extra):
        """
        Wrapper for POST /fapi/v1/order
        Required params vary by type.
        """
        path = "/fapi/v1/order"
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": type_.upper(),
        }
        if quantity is not None:
            params["quantity"] = float(quantity)
        if price is not None:
            params["price"] = str(price)
        if timeInForce:
            params["timeInForce"] = timeInForce
        if reduceOnly:
            params["reduceOnly"] = "true"
        if closePosition:
            params["closePosition"] = "true"
        params.update(extra)
        return self._send("POST", path, params)

    # Query order status (optional)
    def get_order(self, symbol: str, orderId: int = None, origClientOrderId: str = None):
        path = "/fapi/v1/order"
        params = {"symbol": symbol.upper()}
        if orderId is not None:
            params["orderId"] = int(orderId)
        if origClientOrderId is not None:
            params["origClientOrderId"] = origClientOrderId
        return self._send("GET", path, params)

    # Cancel order
    def cancel_order(self, symbol: str, orderId: int = None, origClientOrderId: str = None):
        path = "/fapi/v1/order"
        params = {"symbol": symbol.upper()}
        if orderId is not None:
            params["orderId"] = int(orderId)
        if origClientOrderId is not None:
            params["origClientOrderId"] = origClientOrderId
        return self._send("DELETE", path, params)
