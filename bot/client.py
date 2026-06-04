"""
Binance Futures Testnet API client.

Handles authentication (HMAC-SHA256), request construction,
and response parsing for the Binance Futures Testnet REST API.
"""

import hashlib
import hmac
import logging
import os
import time
from urllib.parse import urlencode

import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("trading_bot.client")

# ── Configuration ───────────────────────────────────────────────────────────
BASE_URL = "https://testnet.binancefuture.com"
REQUEST_TIMEOUT = 10  # seconds


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{status_code}] (code {code}): {message}")


class BinanceClient:
    """
    Low-level client for interacting with the Binance Futures Testnet API.

    Handles request signing, HTTP communication, and error translation.
    All methods log request/response details at DEBUG level.
    """

    def __init__(self, api_key: str | None = None, api_secret: str | None = None):
        """
        Initialise the client.

        Args:
            api_key: Binance Testnet API key. Falls back to BINANCE_API_KEY env var.
            api_secret: Binance Testnet API secret. Falls back to BINANCE_API_SECRET env var.

        Raises:
            ValueError: If API credentials are not provided or found in environment.
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials not found. "
                "Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file "
                "or pass them directly."
            )

        self._http = httpx.Client(
            base_url=BASE_URL,
            timeout=REQUEST_TIMEOUT,
            headers={"X-MBX-APIKEY": self.api_key},
        )
        logger.info("BinanceClient initialised (testnet: %s)", BASE_URL)

    # ── Private helpers ─────────────────────────────────────────────────

    def _sign(self, params: dict) -> dict:
        """Add timestamp and HMAC-SHA256 signature to request params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _handle_response(self, response: httpx.Response) -> dict:
        """
        Parse response JSON and raise BinanceAPIError on error status codes.

        Args:
            response: The httpx Response object.

        Returns:
            Parsed JSON dict on success.

        Raises:
            BinanceAPIError: If the response indicates a Binance error.
        """
        data = response.json()
        logger.debug("Response [%d]: %s", response.status_code, data)

        if response.status_code >= 400:
            code = data.get("code", -1)
            msg = data.get("msg", "Unknown error")
            raise BinanceAPIError(response.status_code, code, msg)

        return data

    # ── Public API methods ──────────────────────────────────────────────

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        stop_price: float | None = None,
        time_in_force: str | None = None,
    ) -> dict:
        """
        Place a new order on Binance Futures Testnet.

        Args:
            symbol: Trading pair (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            order_type: 'MARKET', 'LIMIT', or 'STOP'.
            quantity: Order quantity.
            price: Limit price (required for LIMIT and STOP orders).
            stop_price: Trigger price (required for STOP orders).
            time_in_force: Time-in-force policy (default: 'GTC' for LIMIT/STOP).

        Returns:
            dict: Order response from Binance API.

        Raises:
            BinanceAPIError: On API errors.
            httpx.RequestError: On network errors.
        """
        binance_type = "STOP" if order_type == "STOP_LIMIT" else order_type

        params: dict = {
            "symbol": symbol,
            "side": side,
            "type": binance_type,
            "quantity": str(quantity),
        }

        if order_type in ("LIMIT", "STOP_LIMIT"):
            params["timeInForce"] = time_in_force or "GTC"

        if price is not None:
            params["price"] = str(price)

        if stop_price is not None:
            params["stopPrice"] = str(stop_price)

        logger.debug("Placing order — params: %s", params)
        logger.info(
            "Placing %s %s order: %s %s @ %s",
            side,
            order_type,
            quantity,
            symbol,
            price or "MARKET",
        )

        signed_params = self._sign(params)
        response = self._http.post("/fapi/v1/order", params=signed_params)
        return self._handle_response(response)

    def get_exchange_info(self) -> dict:
        """
        Fetch exchange information (symbols, filters, etc.).

        Returns:
            dict: Exchange info response.
        """
        logger.debug("Fetching exchange info")
        response = self._http.get("/fapi/v1/exchangeInfo")
        return self._handle_response(response)

    def get_account_info(self) -> dict:
        """
        Fetch account information (balances, positions, etc.).

        Returns:
            dict: Account info response.
        """
        logger.debug("Fetching account info")
        signed_params = self._sign({})
        response = self._http.get("/fapi/v2/account", params=signed_params)
        return self._handle_response(response)

    def close(self):
        """Close the underlying HTTP client."""
        self._http.close()
        logger.debug("HTTP client closed")
