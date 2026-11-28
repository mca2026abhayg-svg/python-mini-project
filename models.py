from abc import ABC, abstractmethod
from datetime import date, timedelta


class ValidationError(ValueError):
    pass


def parse_iso_date(value: str, field_name: str = "date") -> date:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} is required")
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValidationError(f"{field_name} must be in YYYY-MM-DD format") from exc


class Member:
    def __init__(self, member_id: str, name: str, email: str, active: bool = True):
        self.member_id = member_id.strip()
        self.name = name.strip()
        self.email = email.strip()
        self.active = active
        self.validate()

    def validate(self) -> None:
        if not self.member_id:
            raise ValidationError("member_id is required")
        if not self.name:
            raise ValidationError("member name is required")
        if not self.email or "@" not in self.email:
            raise ValidationError("valid member email is required")

    def to_dict(self) -> dict:
        return {"member_id": self.member_id, "name": self.name,
                "email": self.email, "active": self.active}

    @classmethod
    def from_dict(cls, data: dict) -> "Member":
        return cls(data["member_id"], data["name"], data["email"],
                   data.get("active", True))

    def __repr__(self) -> str:
        return f"Member(member_id={self.member_id!r}, name={self.name!r})"

    def __str__(self) -> str:
        return f"{self.member_id}: {self.name}"


class Resource(ABC):
    def __init__(self, resource_id: str, title: str, status: str = "available"):
        self.resource_id = resource_id.strip()
        self.title = title.strip()
        self.status = status
        self.validate()

    def validate(self) -> None:
        if not self.resource_id:
            raise ValidationError("resource_id is required")
        if not self.title:
            raise ValidationError("resource title is required")
        if self.status not in {"available", "issued"}:
            raise ValidationError("resource status must be available or issued")

    @abstractmethod
    def loan_period_days(self) -> int:
        pass

    @abstractmethod
    def fine_per_day(self) -> float:
        pass

    def calculate_fine(self, due_date: date, return_date: date) -> float:
        overdue_days = max(0, (return_date - due_date).days)
        return float(overdue_days * self.fine_per_day())

    def to_dict(self) -> dict:
        raise NotImplementedError

    @classmethod
    def from_dict(cls, data: dict) -> "Resource":
        kind = data.get("kind")
        if kind == "book":
            return Book.from_dict(data)
        if kind == "digital":
            return DigitalResource.from_dict(data)
        raise ValidationError(f"unknown resource kind: {kind!r}")

    def __repr__(self) -> str:
        return f"{type(self).__name__}(resource_id={self.resource_id!r}, title={self.title!r})"

    def __str__(self) -> str:
        return f"{self.resource_id}: {self.title} ({self.status})"


class Book(Resource):
    def loan_period_days(self) -> int:
        return 14

    def fine_per_day(self) -> float:
        return 5.0

    def calculate_fine(self, due_date: date, return_date: date) -> float:
        # The first seven days after the due date are a grace period.
        overdue_days = max(0, (return_date - due_date).days - 7)
        return float(overdue_days * self.fine_per_day())

    def to_dict(self) -> dict:
        return {"kind": "book", "resource_id": self.resource_id,
                "title": self.title, "status": self.status}

    @classmethod
    def from_dict(cls, data: dict) -> "Book":
        return cls(data["resource_id"], data["title"], data.get("status", "available"))


class DigitalResource(Resource):
    def loan_period_days(self) -> int:
        return 7

    def fine_per_day(self) -> float:
        return 2.0

    def calculate_fine(self, due_date: date, return_date: date) -> float:
        overdue_days = max(0, (return_date - due_date).days)
        return float(overdue_days * self.fine_per_day())

    def to_dict(self) -> dict:
        return {"kind": "digital", "resource_id": self.resource_id,
                "title": self.title, "status": self.status}

    @classmethod
    def from_dict(cls, data: dict) -> "DigitalResource":
        return cls(data["resource_id"], data["title"], data.get("status", "available"))


class Loan:
    def __init__(self, loan_id: str, member_id: str, resource_id: str,
                 issue_date: str, due_date: str, return_date: str | None = None,
                 fine: float = 0.0):
        self.loan_id = loan_id.strip()
        self.member_id = member_id.strip()
        self.resource_id = resource_id.strip()
        self.issue_date = parse_iso_date(issue_date, "issue_date")
        self.due_date = parse_iso_date(due_date, "due_date")
        self.return_date = parse_iso_date(return_date, "return_date") if return_date else None
        self.fine = float(fine)
        if not self.loan_id:
            raise ValidationError("loan_id is required")
        if not self.member_id:
            raise ValidationError("member_id is required")
        if not self.resource_id:
            raise ValidationError("resource_id is required")
        if self.due_date < self.issue_date:
            raise ValidationError("due_date cannot be before issue_date")
        if self.return_date and self.return_date < self.issue_date:
            raise ValidationError("return_date cannot be before issue_date")
        if self.fine < 0:
            raise ValidationError("fine cannot be negative")

    @property
    def closed(self) -> bool:
        return self.return_date is not None

    def to_dict(self) -> dict:
        return {
            "loan_id": self.loan_id,
            "member_id": self.member_id,
            "resource_id": self.resource_id,
            "issue_date": self.issue_date.isoformat(),
            "due_date": self.due_date.isoformat(),
            "return_date": self.return_date.isoformat() if self.return_date else None,
            "fine": self.fine,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Loan":
        return cls(data["loan_id"], data["member_id"], data["resource_id"],
                   data["issue_date"], data["due_date"],
                   data.get("return_date"), data.get("fine", 0.0))

    def __repr__(self) -> str:
        state = "closed" if self.closed else "active"
        return f"Loan(loan_id={self.loan_id!r}, {state}, fine={self.fine:.2f})"

    def __str__(self) -> str:
        state = "returned" if self.closed else "issued"
        return f"{self.loan_id}: {self.resource_id} to {self.member_id} ({state})"
