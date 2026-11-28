from cli import run_menu
from service import LibraryService
from storage import LibraryRepository, StorageError


def main() -> None:
    try:
        repository = LibraryRepository("data/library.json")
        service = LibraryService(repository)
        run_menu(service)
    except StorageError as exc:
        print(f"Data error: {exc}")


if __name__ == "__main__":
    main()
