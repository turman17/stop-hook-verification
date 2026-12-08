from dataclasses import dataclass, field
from datetime import date

from .money import round_half_up


@dataclass
class Line:
    sku: str
    qty: int
    unit_cents: int

    def amount(self) -> int:
        return self.qty * self.unit_cents


@dataclass
class Invoice:
    id: str
    customer: str
    lines: list[Line] = field(default_factory=list)
    tax_rate_bp: int = 0  # basis points: 2000 = 20%
    due: date | None = None
    discount_percent: int = 0

    def __post_init__(self) -> None:
        if not 0 <= self.discount_percent <= 100:
            raise ValueError("discount_percent must be 0-100")

    def subtotal(self) -> int:
        return sum(line.amount() for line in self.lines)

    def discount(self) -> int:
        return round_half_up(self.subtotal() * self.discount_percent, 100)

    def tax(self) -> int:
        return round_half_up((self.subtotal() - self.discount()) * self.tax_rate_bp, 10_000)

    def total(self) -> int:
        return self.subtotal() - self.discount() + self.tax()

    def is_overdue(self, today: date) -> bool:
        return self.due is not None and today > self.due

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "customer": self.customer,
            "lines": [[l.sku, l.qty, l.unit_cents] for l in self.lines],
            "tax_rate_bp": self.tax_rate_bp,
            "due": self.due.isoformat() if self.due else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Invoice":
        return cls(
            id=data["id"],
            customer=data["customer"],
            lines=[Line(sku, qty, unit) for sku, qty, unit in data["lines"]],
            tax_rate_bp=data["tax_rate_bp"],
            due=date.fromisoformat(data["due"]) if data["due"] else None,
        )
