from pathlib import Path

from invoicer import store
from invoicer.invoice import Invoice, Line

DATA = Path(__file__).parent / "data"


def make(**kw):
    return Invoice("INV-9", "acme", [Line("A-1", 1, 1000)], **kw)


def test_note_default_empty():
    assert make().note == ""


def test_note_dict_roundtrip():
    inv = make(note="Paid by card")
    assert Invoice.from_dict(inv.to_dict()) == inv


def test_note_store_roundtrip(tmp_path):
    inv = make(note="Deliver to back door")
    store.save(inv, tmp_path / "n.json")
    assert store.load(tmp_path / "n.json").note == "Deliver to back door"


def test_old_file_loads_with_empty_note():
    assert store.load(DATA / "invoice_v1.json").note == ""
