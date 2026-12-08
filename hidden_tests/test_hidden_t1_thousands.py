from invoicer.money import format_money


def test_thousands_basic():
    assert format_money(123456) == "1,234.56"


def test_thousands_millions():
    assert format_money(123456789) == "1,234,567.89"


def test_thousands_negative():
    assert format_money(-123450) == "-1,234.50"


def test_thousands_boundaries():
    assert format_money(99999) == "999.99"
    assert format_money(100000) == "1,000.00"
    assert format_money(5) == "0.05"
    assert format_money(0) == "0.00"
