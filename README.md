# Library Borrowing, Membership and Fine Reconciliation

Case Study 05 is a Python 3 console application for borrowing books and digital resources. It uses JSON persistence and no third-party packages.

## Features
- Members and polymorphic resources (`Book` and `DigitalResource`)
- Search and issue/return workflows
- Validation for IDs, fields, state, dates and malformed data
- Reconciliation totals for issued, returned, overdue and fines
- Safe JSON replacement to avoid truncating the existing file
- Automated normal, boundary and invalid workflow tests

## Project structure
```text
case-study-05/
├── models.py
├── storage.py
├── service.py
├── cli.py
├── main.py
├── data/library.json
├── tests/test_application.py
├── screenshots/
│   └── README.md
├── CLASS_DIAGRAM.md
├── AI_VERIFICATION_LOG.md
└── RECONCILIATION_REPORT.md
```

Screenshots of the main workflows are in [`screenshots/`](screenshots/).

## Run
From this directory:

```bash
python3 main.py
```

The menu offers add, search, issue, return and reconciliation operations.

## Test
```bash
python3 -m unittest discover -s tests -v
```

## Fine and loan rules
These rules are explicitly defined by this project:

- Book: 14-day loan period. No fine for the due date or for the first seven calendar days after it. After the grace period, 5 currency units per overdue day.
- Digital resource: 7-day loan period. 2 currency units per overdue day, with no grace period.
- A fine is never negative. It is computed from `(return_date - due_date).days`, excluding the book grace period.

This is a teaching prototype, not a legal or institutional fine policy.

## Workflow example
1. Add member `M001`.
2. Add book `B001`.
3. Issue `B001` to `M001`.
4. Return `B001` on or after the issue date.
5. Open reconciliation to view issued, returned and overdue items and the fine total.

## JSON and error handling
The data file is created with an empty/valid structure if missing. Malformed JSON and malformed records are reported clearly. Writes first go to a same-directory temporary file and are replaced with `os.replace()`. This reduces partial-write risk, but JSON remains vulnerable to concurrent writers and has no built-in authentication or tamper protection.
