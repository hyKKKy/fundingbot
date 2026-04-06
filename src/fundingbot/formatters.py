from __future__ import annotations

from decimal import Decimal
from html import escape

from fundingbot.models import FundingResult


def _format_price(value: Decimal) -> str:
    return f"{value:,.2f}"


def _format_funding_rate(value: Decimal) -> str:
    return f"{value * Decimal('100'):.4f}%"


def _build_table(rows: list[tuple[str, str, str, str, str]]) -> str:
    headers = ("STOCK", "EXCHANGE", "PRICE", "FUNDING RATE", "INTERVAL")

    widths = [
        max(len(headers[0]), *(len(row[0]) for row in rows)),
        max(len(headers[1]), *(len(row[1]) for row in rows)),
        max(len(headers[2]), *(len(row[2]) for row in rows)),
        max(len(headers[3]), *(len(row[3]) for row in rows)),
        max(len(headers[4]), *(len(row[4]) for row in rows)),
    ]

    lines = [
        "Stock Perpetuals",
        "",
        "  ".join(
            (
                headers[0].ljust(widths[0]),
                headers[1].ljust(widths[1]),
                headers[2].rjust(widths[2]),
                headers[3].rjust(widths[3]),
                headers[4].rjust(widths[4]),
            )
        ),
    ]

    for asset, exchange, price, funding_rate, funding_interval in rows:
        lines.append(
            "  ".join(
                (
                    asset.ljust(widths[0]),
                    exchange.ljust(widths[1]),
                    price.rjust(widths[2]),
                    funding_rate.rjust(widths[3]),
                    funding_interval.rjust(widths[4]),
                )
            )
        )

    table = "\n".join(lines)
    return f"<pre>{escape(table)}</pre>"


def format_funding_tables(results: list[FundingResult], rows_per_page: int = 14) -> list[str]:
    rows: list[tuple[str, str, str, str, str]] = []

    for result in results:
        if result.snapshot is not None:
            rows.append(
                (
                    result.snapshot.asset,
                    result.snapshot.exchange,
                    _format_price(result.snapshot.price),
                    _format_funding_rate(result.snapshot.funding_rate),
                    result.snapshot.funding_interval,
                )
            )
            continue

        rows.append((result.asset, result.exchange, "n/a", result.error or "error", "n/a"))

    pages: list[str] = []
    for start in range(0, len(rows), rows_per_page):
        pages.append(_build_table(rows[start : start + rows_per_page]))

    return pages
