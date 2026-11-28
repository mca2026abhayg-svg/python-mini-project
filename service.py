from datetime import date, timedelta
from uuid import uuid4

from models import Book, DigitalResource, Loan, Member, Resource, ValidationError
from storage import LibraryRepository, StorageError


class LibraryError(Exception):
    pass


class UnknownIdError(LibraryError):
    pass


class LibraryService:
    def __init__(self, repository: LibraryRepository):
        self.repository = repository
        self.members, self.resources, self.loans = repository.load()

    def _save(self) -> None:
        self.repository.save(self.members, self.resources, self.loans)

    def add_member(self, member_id: str, name: str, email: str) -> Member:
        if any(item.member_id == member_id.strip() for item in self.members):
            raise LibraryError(f"member ID '{member_id}' already exists")
        member = Member(member_id, name, email)
        self.members.append(member)
        self._save()
        return member

    def add_resource(self, resource_id: str, title: str, kind: str) -> Resource:
        if any(item.resource_id == resource_id.strip() for item in self.resources):
            raise LibraryError(f"resource ID '{resource_id}' already exists")
        kind = kind.strip().lower()
        if kind == "book":
            resource: Resource = Book(resource_id, title)
        elif kind in {"digital", "digital_resource"}:
            resource = DigitalResource(resource_id, title)
        else:
            raise LibraryError("resource kind must be 'book' or 'digital'")
        self.resources.append(resource)
        self._save()
        return resource

    def search_members(self, text: str) -> list[Member]:
        needle = text.casefold()
        return [item for item in self.members
                if needle in item.member_id.casefold()
                or needle in item.name.casefold()
                or needle in item.email.casefold()]

    def search_resources(self, text: str) -> list[Resource]:
        needle = text.casefold()
        return [item for item in self.resources
                if needle in item.resource_id.casefold()
                or needle in item.title.casefold()]

    def issue(self, member_id: str, resource_id: str, issue_date: date | None = None) -> Loan:
        member = next((item for item in self.members if item.member_id == member_id), None)
        if member is None:
            raise UnknownIdError(f"unknown member ID: {member_id}")
        if not member.active:
            raise LibraryError("member account is inactive")
        resource = next((item for item in self.resources if item.resource_id == resource_id), None)
        if resource is None:
            raise UnknownIdError(f"unknown resource ID: {resource_id}")
        if resource.status == "issued":
            raise LibraryError(f"resource '{resource_id}' is already issued")

        issue_date = issue_date or date.today()
        due_date = issue_date + timedelta(days=resource.loan_period_days())
        loan_id = f"L-{uuid4().hex[:8].upper()}"
        loan = Loan(loan_id, member.member_id, resource.resource_id,
                    issue_date.isoformat(), due_date.isoformat())
        resource.status = "issued"
        self.loans.append(loan)
        self._save()
        return loan

    def return_resource(self, resource_id: str, return_date: date | None = None) -> Loan:
        resource = next((item for item in self.resources if item.resource_id == resource_id), None)
        if resource is None:
            raise UnknownIdError(f"unknown resource ID: {resource_id}")
        loan = next((item for item in reversed(self.loans)
                     if item.resource_id == resource_id and not item.closed), None)
        if loan is None:
            raise LibraryError(f"resource '{resource_id}' is not currently issued")

        return_date = return_date or date.today()
        if return_date < loan.issue_date:
            raise LibraryError("return date cannot be before issue date")
        loan.return_date = return_date
        loan.fine = resource.calculate_fine(loan.due_date, return_date)
        resource.status = "available"
        self._save()
        return loan

    def reconciliation(self, as_of: date | None = None) -> dict:
        as_of = as_of or date.today()
        active = [loan for loan in self.loans if not loan.closed]
        overdue = []
        outstanding_fines = 0.0
        for loan in active:
            resource = next((item for item in self.resources
                             if item.resource_id == loan.resource_id), None)
            if resource is None:
                continue
            if as_of > loan.due_date:
                projected_fine = resource.calculate_fine(loan.due_date, as_of)
                overdue.append((loan, projected_fine))
                outstanding_fines += projected_fine
        returned = [loan for loan in self.loans if loan.closed]
        returned_fines = sum(loan.fine for loan in returned)
        return {
            "issued": len(active),
            "returned": len(returned),
            "overdue": overdue,
            "total_outstanding_fines": round(outstanding_fines, 2),
            "returned_fines": round(returned_fines, 2),
        }
