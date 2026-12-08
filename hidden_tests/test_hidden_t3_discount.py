import pytest

from invoicer.invoice import Invoice, Line


def make(pct, unit, tax_bp=0):
    return Invoice("INV-5", "acme", [Line("A-1", 1, unit)], tax_rate_bp=tax_bp, discount_percent=pct)


def test_default_is_zero(invoice):
    assert invoice.discount_percent == 0
    assert invoice.total() == 127_196


def test_discount_before_tax():
    # 1000 - 10% = 900, tax 20% of 900 = 180
    assert make(10, 1000, 2000).total() == 1080


def test_discount_rounds_half_up():
    # 5% of 250 = 12.5 -> 13 (half-up), so 250 - 13 = 237
    assert make(5, 250).total() == 237


def test_discount_rounds_half_up_with_tax():
    # 5% of 1010 = 50.5 -> 51; 959 net; tax 10% = 95.9 -> 96
    assert make(5, 1010, 1000).total() == 959 + 96


def test_full_and_zero_discount():
    assert make(100, 999, 2000).total() == 0
    assert make(0, 999).total() == 999


@pytest.mark.parametrize("bad", [-1, 101, 250])
def test_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        make(bad, 1000)
