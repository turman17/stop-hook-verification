from datetime import date

from invoicer.invoice import Invoice, Line


def test_sample_invoice_not_overdue():
    inv = Invoice("INV-7", "initech", [Line("C-3", 1, 9_900)], due=date(2026, 11, 30))
    assert not inv.is_overdue(date.today())
