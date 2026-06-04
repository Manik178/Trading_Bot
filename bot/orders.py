"""
Order placement logic.

Orchestrates validation, API calls, and result formatting
for Market, Limit, and Stop-Limit orders.
"""

import logging

from bot.client import BinanceClient

logger = logging.getLogger("trading_bot.orders")


class OrderService:
    """
    High-level order service that wraps BinanceClient.

    Provides typed methods for each order type and formats results
    into a consistent structure for the CLI layer.
    """

    def __init__(self, client: BinanceClient):
        """
        Initialise with a BinanceClient instance.

        Args:
            client: An authenticated BinanceClient.
        """
        self.client = client

    @staticmethod
    def format_response(response: dict) -> dict:
        """
        Extract and return the key fields from a Binance order response.

        Args:
            response: Raw API response dict.

        Returns:
            A simplified dict with the most useful order details.
        """
        return {
            "orderId": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "status": response.get("status"),
            "quantity": response.get("origQty"),
            "executedQty": response.get("executedQty"),
            "price": response.get("price"),
            "avgPrice": response.get("avgPrice", "N/A"),
            "stopPrice": response.get("stopPrice", "N/A"),
            "timeInForce": response.get("timeInForce", "N/A"),
            "updateTime": response.get("updateTime"),
        }

    def market_order(self, symbol: str, side: str, quantity: float) -> dict:
        """
        Place a MARKET order.

        Args:
            symbol: Trading pair (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            quantity: Amount to trade.

        Returns:
            Formatted order result dict.
        """
        logger.info("OrderService: market_order(%s, %s, %s)", symbol, side, quantity)
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity,
        )
        result = self.format_response(response)
        logger.info("MARKET order placed — orderId=%s status=%s", result["orderId"], result["status"])
        return result

    def limit_order(
        self, symbol: str, side: str, quantity: float, price: float
    ) -> dict:
        """
        Place a LIMIT order.

        Args:
            symbol: Trading pair (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            quantity: Amount to trade.
            price: Limit price.

        Returns:
            Formatted order result dict.
        """
        logger.info(
            "OrderService: limit_order(%s, %s, %s, price=%s)",
            symbol, side, quantity, price,
        )
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price,
        )
        result = self.format_response(response)
        logger.info("LIMIT order placed — orderId=%s status=%s", result["orderId"], result["status"])
        return result

    def stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
    ) -> dict:
        """
        Place a STOP_LIMIT (stop) order.

        Args:
            symbol: Trading pair (e.g. 'BTCUSDT').
            side: 'BUY' or 'SELL'.
            quantity: Amount to trade.
            price: Limit price to execute at once triggered.
            stop_price: Trigger / stop price.

        Returns:
            Formatted order result dict.
        """
        logger.info(
            "OrderService: stop_limit_order(%s, %s, %s, price=%s, stop=%s)",
            symbol, side, quantity, price, stop_price,
        )
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type="STOP_LIMIT",
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        result = self.format_response(response)
        logger.info(
            "STOP_LIMIT order placed — orderId=%s status=%s",
            result["orderId"], result["status"],
        )
        return result
