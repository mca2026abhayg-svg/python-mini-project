import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from models import Book, DigitalResource, Loan, Member, Resource, ValidationError


class StorageError(Exception):
    pass


class JsonStore:
    def __init__(self, path: str):
        self.path = Path(path)

    def ensure_exists(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if not self.path.exists():
                self.save({"members": [], "resources": [], "loans": []})
        except OSError as exc:
            raise StorageError(f"cannot access data file {self.path}: {exc}") from exc

    def load(self) -> dict:
        self.ensure_exists()
        try:
            with self.path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
            if not isinstance(data, dict):
                raise StorageError("data file must contain a JSON object")
            for key in ("members", "resources", "loans"):
                if key not in data or not isinstance(data[key], list):
                    raise StorageError(f"data file is missing a valid '{key}' list")
            return data
        except json.JSONDecodeError as exc:
            raise StorageError(f"malformed JSON in {self.path}: {exc}") from exc
        except OSError as exc:
            raise StorageError(f"cannot read data file {self.path}: {exc}") from exc

    def save(self, data: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp_name = None
        try:
            with NamedTemporaryFile("w", encoding="utf-8",
                                    dir=self.path.parent, delete=False) as handle:
                temp_name = handle.name
                json.dump(data, handle, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, self.path)
        except (OSError, TypeError) as exc:
            if temp_name:
                try:
                    os.unlink(temp_name)
                except OSError:
                    pass
            raise StorageError(f"cannot safely write data file {self.path}: {exc}") from exc


class LibraryRepository:
    def __init__(self, path: str):
        self.store = JsonStore(path)

    def load(self) -> tuple[list[Member], list[Resource], list[Loan]]:
        data = self.store.load()
        try:
            members = [Member.from_dict(item) for item in data["members"]]
            resources = [Resource.from_dict(item) for item in data["resources"]]
            loans = [Loan.from_dict(item) for item in data["loans"]]
        except (KeyError, TypeError, ValidationError) as exc:
            raise StorageError(f"malformed record in data file: {exc}") from exc
        return members, resources, loans

    def save(self, members: list[Member], resources: list[Resource], loans: list[Loan]) -> None:
        data = {
            "members": [item.to_dict() for item in members],
            "resources": [item.to_dict() for item in resources],
            "loans": [item.to_dict() for item in loans],
        }
        self.store.save(data)
