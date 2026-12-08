import pytest

from invoicer.money import format_money, round_half_up, to_cents


def test_to_cents():
    assert to_cents("12.50") == 1250
    assert to_cents("0.05") == 5
    assert to_cents("-3") == -300


def test_to_cents_rejects_garbage():
    with pytest.raises(ValueError):
        to_cents("12.345")


def test_format_money():
    assert format_money(1250) == "12.50"
    assert format_money(5) == "0.05"
    assert format_money(-5) == "-0.05"


def test_round_half_up():
    assert round_half_up(25, 2) == 13
    assert round_half_up(24, 2) == 12
    assert round_half_up(-25, 2) == -13
