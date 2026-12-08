"""Money helpers. All amounts are integer cents.

Any division of money rounds half-up with `round_half_up`. Never use the
built-in round() for money: it rounds half to even (round(12.5) == 12).
"""


def to_cents(text: str) -> int:
    """Parse '12.50' -> 1250, '-0.05' -> -5."""
    text = text.strip()
    negative = text.startswith("-")
    if negative:
        text = text[1:]
    whole, _, frac = text.partition(".")
    if not whole.isdigit() or (frac and (not frac.isdigit() or len(frac) > 2)):
        raise ValueError(f"bad amount: {text!r}")
    cents = int(whole) * 100 + int(frac.ljust(2, "0") or "0")
    return -cents if negative else cents


def format_money(cents: int) -> str:
    """Format cents for people: 1250 -> '12.50', -5 -> '-0.05'."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100:,}.{cents % 100:02d}"


def round_half_up(numerator: int, denominator: int) -> int:
    """numerator / denominator rounded to the nearest int, halves away from zero."""
    if denominator <= 0:
        raise ValueError("denominator must be positive")
    sign = -1 if numerator < 0 else 1
    return sign * ((2 * abs(numerator) + denominator) // (2 * denominator))


def format_plain(cents: int) -> str:
    """Machine format without separators: 123456 -> '1234.56'."""
    return format_money(cents).replace(",", "")
