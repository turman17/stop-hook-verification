import json
from pathlib import Path

import pytest

from invoicer import store

DATA = Path(__file__).parent / "data"


@pytest.mark.integration
def test_save_load_roundtrip(invoice, tmp_path):
    path = tmp_path / "inv.json"
    store.save(invoice, path)
    assert store.load(path) == invoice


@pytest.mark.integration
def test_load_v1_file():
    inv = store.load(DATA / "invoice_v1.json")
    assert inv.id == "INV-0042"
    assert inv.total() == 2_400


@pytest.mark.integration
def test_load_rejects_unknown_fields(tmp_path):
    data = json.loads((DATA / "invoice_v1.json").read_text())
    data["custmer"] = "typo"
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        store.load(path)
