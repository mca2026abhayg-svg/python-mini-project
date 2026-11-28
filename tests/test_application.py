import os
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models import Book, DigitalResource, Member, ValidationError
from service import LibraryError, LibraryService, UnknownIdError
from storage import LibraryRepository, StorageError


class LibraryServiceTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tempdir.name, "library.json")
        self.service = LibraryService(LibraryRepository(self.path))

    def tearDown(self):
        self.tempdir.cleanup()

    def test_full_workflow_and_persistence(self):
        member = self.service.add_member("M100", "Test Student", "test@example.edu")
        resource = self.service.add_resource("B100", "Python Testing", "book")
        loan = self.service.issue(member.member_id, resource.resource_id, date(2026, 1, 1))
        self.assertEqual(resource.status, "issued")
        returned = self.service.return_resource(resource.resource_id, date(2026, 1, 10))
        self.assertTrue(returned.closed)
        self.assertEqual(resource.status, "available")

        reloaded = LibraryService(LibraryRepository(self.path))
        self.assertEqual(len(reloaded.members), 1)
        self.assertEqual(len(reloaded.resources), 1)
        self.assertEqual(len(reloaded.loans), 1)

    def test_book_grace_period_boundary(self):
        book = Book("B1", "Grace Test")
        self.assertEqual(book.calculate_fine(date(2026, 1, 1), date(2026, 1, 8)), 0)
        self.assertEqual(book.calculate_fine(date(2026, 1, 1), date(2026, 1, 9)), 5)

    def test_digital_resource_rule(self):
        digital = DigitalResource("D1", "Lecture PDF")
        self.assertEqual(digital.loan_period_days(), 7)
        self.assertEqual(digital.calculate_fine(date(2026, 1, 1), date(2026, 1, 3)), 4)

    def test_duplicate_and_unknown_ids(self):
        self.service.add_member("M1", "One", "one@example.edu")
        with self.assertRaises(LibraryError):
            self.service.add_member("M1", "Duplicate", "dup@example.edu")
        with self.assertRaises(UnknownIdError):
            self.service.issue("M404", "B404")

    def test_already_issued_resource(self):
        self.service.add_member("M1", "One", "one@example.edu")
        self.service.add_resource("B1", "One Book", "book")
        self.service.issue("M1", "B1", date(2026, 1, 1))
        with self.assertRaises(LibraryError):
            self.service.issue("M1", "B1", date(2026, 1, 2))

    def test_invalid_return_and_date(self):
        self.service.add_member("M1", "One", "one@example.edu")
        self.service.add_resource("B1", "One Book", "book")
        loan = self.service.issue("M1", "B1", date(2026, 1, 10))
        with self.assertRaises(LibraryError):
            self.service.return_resource("B1", date(2026, 1, 9))
        with self.assertRaises(LibraryError):
            self.service.return_resource("B404")
        with self.assertRaises(ValidationError):
            Member("M2", "", "bad")

    def test_overdue_reconciliation(self):
        self.service.add_member("M1", "One", "one@example.edu")
        self.service.add_resource("D1", "PDF", "digital")
        loan = self.service.issue("M1", "D1", date(2026, 1, 1))
        report = self.service.reconciliation(date(2026, 1, 20))
        self.assertEqual(report["issued"], 1)
        self.assertEqual(report["returned"], 0)
        self.assertEqual(len(report["overdue"]), 1)
        self.assertEqual(report["overdue"][0][0].loan_id, loan.loan_id)
        self.assertEqual(report["total_outstanding_fines"], 24.0)

    def test_returned_fines_are_not_counted_as_outstanding(self):
        self.service.add_member("M1", "One", "one@example.edu")
        self.service.add_resource("D1", "PDF", "digital")
        self.service.issue("M1", "D1", date(2026, 1, 1))
        self.service.return_resource("D1", date(2026, 1, 20))

        report = self.service.reconciliation(date(2026, 1, 20))
        self.assertEqual(report["issued"], 0)
        self.assertEqual(report["returned"], 1)
        self.assertEqual(report["overdue"], [])
        self.assertEqual(report["returned_fines"], 24.0)
        self.assertEqual(report["total_outstanding_fines"], 0.0)

    def test_malformed_data_file(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{bad")
        with self.assertRaises(StorageError):
            LibraryRepository(self.path).load()


if __name__ == "__main__":
    unittest.main()
