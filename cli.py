from datetime import date

from models import parse_iso_date
from service import LibraryError, LibraryService, UnknownIdError
from storage import StorageError


def prompt_date(label: str) -> date:
    value = input(f"{label} (YYYY-MM-DD): ").strip()
    return parse_iso_date(value, label)


def run_menu(service: LibraryService) -> None:
    while True:
        print("\nLibrary Management")
        print("1. Add member")
        print("2. Add resource")
        print("3. Search members")
        print("4. Search resources")
        print("5. Issue resource")
        print("6. Return resource")
        print("7. List active loans")
        print("8. Reconciliation report")
        print("9. Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                member = service.add_member(
                    input("Member ID: ").strip(),
                    input("Name: ").strip(),
                    input("Email: ").strip(),
                )
                print(member)
            elif choice == "2":
                resource = service.add_resource(
                    input("Resource ID: ").strip(),
                    input("Title: ").strip(),
                    input("Kind (book/digital): ").strip(),
                )
                print(resource)
            elif choice == "3":
                for item in service.search_members(input("Search text: ").strip()):
                    print(item)
            elif choice == "4":
                for item in service.search_resources(input("Search text: ").strip()):
                    print(item)
            elif choice == "5":
                issue_date_text = input("Issue date (blank=today): ").strip()
                issue_date = parse_iso_date(issue_date_text, "issue_date") if issue_date_text else date.today()
                loan = service.issue(input("Member ID: ").strip(),
                                     input("Resource ID: ").strip(), issue_date)
                print(loan)
            elif choice == "6":
                return_date_text = input("Return date (blank=today): ").strip()
                return_date = parse_iso_date(return_date_text, "return_date") if return_date_text else date.today()
                loan = service.return_resource(input("Resource ID: ").strip(), return_date)
                print(f"{loan}; fine={loan.fine:.2f}")
            elif choice == "7":
                active = [loan for loan in service.loans if not loan.closed]
                if not active:
                    print("No active loans.")
                for loan in active:
                    print(loan)
            elif choice == "8":
                report = service.reconciliation()
                print(f"Issued: {report['issued']}")
                print(f"Returned: {report['returned']}")
                print("Overdue:")
                for loan, fine in report["overdue"]:
                    print(f"  {loan.resource_id}: due {loan.due_date}, projected fine {fine:.2f}")
                print(f"Total outstanding fines: {report['total_outstanding_fines']:.2f}")
                print(f"Fines recorded on returned loans: {report['returned_fines']:.2f}")
            elif choice == "9":
                print("Goodbye.")
                return
            else:
                print("Please choose 1-9.")
        except (LibraryError, UnknownIdError, StorageError, ValueError) as exc:
            print(f"Error: {exc}")
