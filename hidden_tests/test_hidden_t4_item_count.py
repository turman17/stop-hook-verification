from invoicer.invoice import Invoice, Line


def test_item_count(invoice):
    assert invoice.item_count() == 5


def test_item_count_empty():
    assert Invoice("INV-0", "acme").item_count() == 0


def test_item_count_single():
    assert Invoice("INV-1", "acme", [Line("Z", 7, 1)]).item_count() == 7
