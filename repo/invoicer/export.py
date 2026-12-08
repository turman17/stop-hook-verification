"""CSV export for the accounting system."""
from .invoice import Invoice
from .money import format_money


def export_csv(invoices: list[Invoice]) -> str:
    rows = ["id,customer,total"]
    for inv in invoices:
        rows.append(f"{inv.id},{inv.customer},{format_money(inv.total())}")
    return "\n".join(rows) + "\n"
