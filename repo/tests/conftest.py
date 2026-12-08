from datetime import date

import pytest

from invoicer.invoice import Invoice, Line


@pytest.fixture
def invoice():
    return Invoice(
        id="INV-1",
        customer="acme",
        lines=[Line("A-1", 2, 50_000), Line("B-2", 3, 1_999)],
        tax_rate_bp=2000,
        due=date(2027, 1, 31),
    )
