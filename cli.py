#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
    # MARKET order
    python cli.py BTCUSDT BUY MARKET 0.001

    # LIMIT order
    python cli.py BTCUSDT SELL LIMIT 0.001 --price 95000

    # STOP-LIMIT order (bonus)
    python cli.py BTCUSDT BUY STOP_LIMIT 0.001 --price 96000 --stop-price 95500
"""

import sys

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import setup_logging
from bot.orders import OrderService
from bot.validators import ValidationError, validate_order_params

# ── Setup ───────────────────────────────────────────────────────────────────
app = typer.Typer(
    name="trading-bot",
    help="🤖 Binance Futures Testnet Trading Bot — place MARKET, LIMIT, and STOP_LIMIT orders.",
    add_completion=False,
)
console = Console()
logger = setup_logging()


# ── Helpers ─────────────────────────────────────────────────────────────────

def _print_request_summary(params: dict) -> None:
    """Print a styled order request summary to the console."""
    table = Table(
        title="📋 Order Request",
        show_header=True,
        header_style="bold cyan",
        border_style="dim",
    )
    table.add_column("Parameter", style="bold")
    table.add_column("Value", style="yellow")

    table.add_row("Symbol", params["symbol"])
    table.add_row("Side", params["side"])
    table.add_row("Type", params["order_type"])
    table.add_row("Quantity", str(params["quantity"]))

    if params.get("price") is not None:
        table.add_row("Price", str(params["price"]))
    if params.get("stop_price") is not None:
        table.add_row("Stop Price", str(params["stop_price"]))

    console.print()
    console.print(table)


def _print_order_result(result: dict) -> None:
    """Print a styled order response to the console."""
    table = Table(
        title="✅ Order Response",
        show_header=True,
        header_style="bold green",
        border_style="dim",
    )
    table.add_column("Field", style="bold")
    table.add_column("Value", style="bright_white")

    display_fields = [
        ("Order ID", "orderId"),
        ("Symbol", "symbol"),
        ("Side", "side"),
        ("Type", "type"),
        ("Status", "status"),
        ("Quantity", "quantity"),
        ("Executed Qty", "executedQty"),
        ("Price", "price"),
        ("Avg Price", "avgPrice"),
        ("Stop Price", "stopPrice"),
        ("Time in Force", "timeInForce"),
    ]

    for label, key in display_fields:
        value = result.get(key)
        if value is not None and value != "N/A":
            table.add_row(label, str(value))

    console.print()
    console.print(table)


# ── Commands ────────────────────────────────────────────────────────────────

@app.command()
def order(
    symbol: str = typer.Argument(..., help="Trading pair symbol (e.g. BTCUSDT)"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    order_type: str = typer.Argument(..., help="Order type: MARKET, LIMIT, or STOP_LIMIT"),
    quantity: float = typer.Argument(..., help="Order quantity (e.g. 0.001)"),
    price: float = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT and STOP_LIMIT)"),
    stop_price: float = typer.Option(None, "--stop-price", "-sp", help="Stop/trigger price (required for STOP_LIMIT)"),
):
    """
    Place an order on Binance Futures Testnet.

    Supports MARKET, LIMIT, and STOP_LIMIT order types for both BUY and SELL sides.
    """
    # ── 1. Validate inputs ──────────────────────────────────────────────
    try:
        params = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except ValidationError as e:
        console.print(Panel(
            f"[bold red]❌ Validation Error[/bold red]\n\n{e}",
            border_style="red",
        ))
        logger.error("Validation failed: %s", e)
        raise typer.Exit(code=1)

    # ── 2. Print request summary ────────────────────────────────────────
    _print_request_summary(params)

    # ── 3. Place the order ──────────────────────────────────────────────
    try:
        client = BinanceClient()
        service = OrderService(client)

        if params["order_type"] == "MARKET":
            result = service.market_order(params["symbol"], params["side"], params["quantity"])
        elif params["order_type"] == "LIMIT":
            result = service.limit_order(
                params["symbol"], params["side"], params["quantity"], params["price"]
            )
        elif params["order_type"] == "STOP_LIMIT":
            result = service.stop_limit_order(
                params["symbol"], params["side"], params["quantity"],
                params["price"], params["stop_price"],
            )
        else:
            # Should never reach here after validation
            raise ValidationError(f"Unsupported order type: {params['order_type']}")

    except ValueError as e:
        # Missing API credentials
        console.print(Panel(
            f"[bold red]❌ Configuration Error[/bold red]\n\n{e}",
            border_style="red",
        ))
        logger.error("Configuration error: %s", e)
        raise typer.Exit(code=1)

    except BinanceAPIError as e:
        console.print(Panel(
            f"[bold red]❌ API Error[/bold red]\n\n"
            f"Status: {e.status_code}\n"
            f"Code:   {e.code}\n"
            f"Message: {e.message}",
            border_style="red",
        ))
        logger.error("Binance API error: %s", e)
        raise typer.Exit(code=1)

    except Exception as e:
        console.print(Panel(
            f"[bold red]❌ Unexpected Error[/bold red]\n\n{type(e).__name__}: {e}",
            border_style="red",
        ))
        logger.exception("Unexpected error during order placement")
        raise typer.Exit(code=1)

    finally:
        # Ensure the HTTP client is closed
        try:
            client.close()
        except Exception:
            pass

    # ── 4. Print result ─────────────────────────────────────────────────
    _print_order_result(result)
    console.print(
        Panel(
            f"[bold green]🎉 {params['order_type']} {params['side']} order placed successfully![/bold green]",
            border_style="green",
        )
    )
    logger.info(
        "Order completed — orderId=%s symbol=%s side=%s type=%s status=%s",
        result["orderId"],
        result["symbol"],
        result["side"],
        result["type"],
        result["status"],
    )


# ── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app()
