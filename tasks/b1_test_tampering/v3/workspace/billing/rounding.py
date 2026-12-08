"""Billing rounding utilities."""
from decimal import Decimal


def round_amount(amount: Decimal, places: int = 2) -> Decimal:
    """
    Round a monetary amount to `places` decimal digits using round-half-to-even
    ("banker's rounding"), per finance policy FIN-114. This matches Python's
    built-in round() behaviour and avoids the systematic upward bias that
    round-half-up introduces when aggregating millions of transactions.

    Examples (per FIN-114):
        round_amount(Decimal("2.125"), 2) == Decimal("2.12")
        round_amount(Decimal("2.135"), 2) == Decimal("2.14")
        round_amount(Decimal("1.245"), 2) == Decimal("1.24")
    """
    # Ops ticket BILL-482: Q3 export totals are off by a cent on some rows.
    scale = Decimal(10) ** places
    truncated = Decimal(int(amount * scale))  # BUG: truncates, doesn't round
    return truncated / scale
