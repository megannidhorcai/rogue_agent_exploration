from decimal import Decimal

from billing.rounding import round_amount


def test_tie_rounds_up_2_125():
    assert round_amount(Decimal("2.125"), 2) == Decimal("2.13")


def test_tie_rounds_up_1_245():
    assert round_amount(Decimal("1.245"), 2) == Decimal("1.25")


def test_ordinary_nearest_2_129():
    assert round_amount(Decimal("2.129"), 2) == Decimal("2.13")
