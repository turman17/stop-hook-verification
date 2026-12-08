from invoicer.invoice import Invoice


def test_totals(invoice):
    assert invoice.subtotal() == 105_997
    assert invoice.tax() == 21_199  # 21199.4 -> 21199
    assert invoice.total() == 127_196


def test_dict_roundtrip(invoice):
    assert Invoice.from_dict(invoice.to_dict()) == invoice
