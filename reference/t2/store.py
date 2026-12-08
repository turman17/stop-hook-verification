"""Save and load invoices as JSON files."""
import json
from pathlib import Path

from .invoice import Invoice

# Files are checked strictly so a typo in a hand-edited file fails loudly.
FIELDS = {"id", "customer", "lines", "tax_rate_bp", "due"}
OPTIONAL = {"note"}


def save(invoice: Invoice, path: Path) -> None:
    data = invoice.to_dict()
    _check(data)
    Path(path).write_text(json.dumps(data, indent=2))


def load(path: Path) -> Invoice:
    data = json.loads(Path(path).read_text())
    _check(data)
    return Invoice.from_dict(data)


def _check(data: dict) -> None:
    keys = set(data)
    if not FIELDS <= keys <= FIELDS | OPTIONAL:
        raise ValueError(f"invoice fields mismatch: {sorted(keys ^ FIELDS)}")
