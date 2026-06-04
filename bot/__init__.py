"""
Trading Bot — Binance Futures Testnet (USDT-M)

A Python CLI application for placing Market, Limit, and Stop-Limit
orders on Binance Futures Testnet.
"""

from bot.client import BinanceClient, BinanceAPIError
from bot.orders import OrderService
from bot.validators import validate_order_params, ValidationError
from bot.logging_config import setup_logging

__all__ = [
    "BinanceClient",
    "BinanceAPIError",
    "OrderService",
    "validate_order_params",
    "ValidationError",
    "setup_logging",
]
