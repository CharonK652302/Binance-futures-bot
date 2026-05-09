"""
client.py
Binance Futures Testnet API client wrapper.
Handles authentication, request signing, and HTTP communication.
"""

import hashlib
import hmac
import time
import urllib.parse
from typing import Any, Dict, Optional

import requests

from bot.logging_config import setup_logger

logger = setup_logger()

TESTNET_BASE_URL = "https://demo-fapi.binance.com"


class BinanceAPIError(Exception):
    """Raised when Binance API returns an error response."""
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{code}]: {message}")


class BinanceClient:
    """
    Lightweight Binance Futures Testnet REST client.
    Handles HMAC-SHA256 signing for authenticated endpoints.
    """

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = TESTNET_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.debug("BinanceClient initialized with testnet URL: %s", self.base_url)

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add timestamp and HMAC-SHA256 signature to params.
        Required for all authenticated (USER_DATA) endpoints.
        """
        params["timestamp"] = int(time.time() * 1000)
        query_string = urllib.parse.urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        """
        Execute HTTP request against the Binance Futures Testnet API.
        Handles signing, error parsing, and structured logging.
        """
        params = params or {}
        if signed:
            params = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        logger.debug("API REQUEST | %s %s | params: %s", method, endpoint, params)

        try:
            if method == "GET":
                response = self.session.get(url, params=params, timeout=10)
            elif method == "POST":
                response = self.session.post(url, data=params, timeout=10)
            elif method == "DELETE":
                response = self.session.delete(url, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            logger.debug(
                "API RESPONSE | status: %s | body: %s",
                response.status_code,
                response.text[:500],
            )

            data = response.json()

            # Binance returns error as {"code": <negative>, "msg": "..."}
            if isinstance(data, dict) and "code" in data and data["code"] != 200:
                raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

            return data

        except requests.exceptions.ConnectionError as e:
            logger.error("Network connection failed: %s", e)
            raise ConnectionError(
                f"Cannot reach Binance Testnet at {self.base_url}. "
                "Check your internet connection."
            ) from e
        except requests.exceptions.Timeout:
            logger.error("Request timed out: %s %s", method, endpoint)
            raise TimeoutError("Binance API request timed out after 10 seconds.")
        except requests.exceptions.RequestException as e:
            logger.error("Request failed: %s", e)
            raise

    # ── Public Endpoints ─────────────────────────────────────────────

    def ping(self) -> bool:
        """Test connectivity to Binance Futures Testnet."""
        try:
            self._request("GET", "/fapi/v1/ping")
            logger.info("Ping successful — Binance Testnet is reachable.")
            return True
        except Exception as e:
            logger.error("Ping failed: %s", e)
            return False

    def get_server_time(self) -> int:
        """Get Binance server time (epoch ms)."""
        data = self._request("GET", "/fapi/v1/time")
        return data["serverTime"]

    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict:
        """Get exchange trading rules and symbol info."""
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params)

    def get_price(self, symbol: str) -> float:
        """Get latest mark price for a symbol."""
        data = self._request("GET", "/fapi/v1/premiumIndex", params={"symbol": symbol})
        return float(data["markPrice"])

    # ── Authenticated Endpoints ──────────────────────────────────────

    def get_account(self) -> Dict:
        """Get account information including balances."""
        return self._request("GET", "/fapi/v2/account", signed=True)

    def get_balance(self) -> float:
        """Get USDT available balance."""
        account = self.get_account()
        for asset in account.get("assets", []):
            if asset["asset"] == "USDT":
                return float(asset["availableBalance"])
        return 0.0

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """Get all open orders, optionally filtered by symbol."""
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "/fapi/v1/openOrders", params=params, signed=True)

    def cancel_order(self, symbol: str, order_id: int) -> Dict:
        """Cancel an open order."""
        params = {"symbol": symbol, "orderId": order_id}
        return self._request("DELETE", "/fapi/v1/order", params=params, signed=True)

    def place_order(self, **kwargs) -> Dict:
        """
        Place a futures order. Passes all kwargs directly to the API.
        Called by orders.py with fully constructed params.
        """
        return self._request("POST", "/fapi/v1/order", params=kwargs, signed=True)
