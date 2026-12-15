import os
import shutil
import logging
from pathlib import Path
from datetime import datetime

SOURCE_DIR = Path(__file__).parent / "test_files"
LOG_FILE = Path(__file__).parent / "organizer.log"

FILE_CATEGORIES = {

    "Documents": [
        ".pdf", ".doc", ".docx", ".txt",
        ".xls", ".xlsx", ".ppt", ".pptx",
        ".csv", ".rtf", ".odt"
    ],

    "Images": [
        ".jpg", ".jpeg", ".png", ".gif",
        ".bmp", ".svg", ".webp", ".tiff",
        ".ico", ".heic"
    ],

    "Videos": [
        ".mp4", ".mkv", ".avi", ".mov",
        ".wmv", ".flv", ".webm", ".mpeg"
    ],

    "Audio": [
        ".mp3", ".wav", ".aac", ".flac",
        ".ogg", ".m4a", ".wma"
    ],

    "Archives": [
        ".zip", ".rar", ".7z", ".tar",
        ".gz", ".bz2", ".xz"
    ],

    "Code": [
        ".py", ".js", ".html", ".css",
        ".java", ".cpp", ".c", ".php",
        ".json", ".xml", ".sql", ".ts",
        ".jsx", ".tsx", ".ipynb"
    ],

    "Executables": [
        ".exe", ".msi", ".bat", ".sh",
        ".apk", ".app", ".deb", ".rpm"
    ]
}

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

stats = {
    "total_scanned": 0,
    "moved": 0,
    "skipped": 0,
    "errors": 0,
    "categories": {}
}

def get_file_category(file_path):
    extension = file_path.suffix.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"

def get_unique_destination(destination):
    if not destination.exists():
        return destination

    parent = destination.parent
    stem = destination.stem
    suffix = destination.suffix

    counter = 1

    while True:
        new_name = f"{stem}_{counter}{suffix}"
        new_destination = parent / new_name

        if not new_destination.exists():
            return new_destination
        counter += 1

def create_category_folder(source_dir, category):
    folder_path = source_dir / category
    folder_path.mkdir(
        parents=True,
        exist_ok=True
    )
    return folder_path

def move_file(file_path, source_dir):
    try:
        category = get_file_category(file_path)
        destination_folder = create_category_folder(
            source_dir,
            category
        )

        destination = destination_folder / file_path.name
        destination = get_unique_destination(destination)

        shutil.move(
            str(file_path),
            str(destination)
        )

        stats["moved"] += 1
        stats["categories"][category] = (
            stats["categories"].get(category, 0) + 1
        )

        logging.info(f"Moved: {file_path.name} -> {destination}")
        print(f"[MOVED] {file_path.name} -> {category}/{destination.name}")

    except PermissionError as error:
        stats["errors"] += 1
        logging.error(f"Permission denied: {file_path} - {error}")

        print(f"[ERROR] Permission denied: {file_path.name}")

    except FileNotFoundError as error:
        stats["errors"] += 1
        logging.error(f"File not found: {file_path} - {error}")

        print(f"[ERROR] File not found: {file_path.name}")

    except OSError as error:
        stats["errors"] += 1
        logging.error(f"Unable to move {file_path}: {error}")

        print(f"[ERROR] Unable to move: {file_path.name}")

def organize_directory(source_dir):
    source_dir = Path(source_dir).expanduser()

    if not source_dir.exists():
        print("\nError: Directory does not exist!")
        return False

    if not source_dir.is_dir():
        print("\nError: Provided path is not a directory!")
        return False

    print("\nScanning directory...")

    try:
        with os.scandir(source_dir) as entries:

            for entry in entries:
                stats["total_scanned"] += 1

                if not entry.is_file(follow_symlinks=False):
                    continue

                file_path = Path(entry.path)
                move_file(file_path, source_dir)
        return True

    except PermissionError:
        print("\nError: Permission denied while accessing directory.")

        logging.error(f"Permission denied accessing directory: {source_dir}")
        return False

    except OSError as error:
        print(f"\nError scanning directory: {error}")

        logging.error(f"Directory scanning error: {error}")
        return False

def display_summary():
    print("\n" + "=" * 55)
    print("             ORGANIZATION SUMMARY")
    print("=" * 55)
    print(f"\nTotal files scanned : {stats['total_scanned']}")
    print(f"Files moved         : {stats['moved']}")
    print(f"Errors              : {stats['errors']}")
    print("\nCategory-wise breakdown:")
    print("-" * 40)

    if stats["categories"]:
        for category, count in sorted(stats["categories"].items()):
            print(f"{category:<20} : {count}")

    else:
        print("No files were moved.")

    print("-" * 40)
    print(
        f"\nExecution completed: "
        f"{datetime.now().strftime('%d-%m-%Y %I:%M:%S %p')}"
    )

    print(f"Log file: {LOG_FILE}")
    print("\nThank you for using Smart File Organizer!")

def main():
    print("\n" + "=" * 55)
    print("             SMART FILE ORGANIZER")
    print("=" * 55)
    print(f"\nTarget directory: {SOURCE_DIR}")
    print("\nThis program will move files into category folders.")
    confirmation = input(
        "\nDo you want to continue? (yes/no): "
    ).strip().lower()

    if confirmation not in ("yes", "y"):
        print("\nOperation cancelled.")
        return

    print("\nStarting file organization...")

    success = organize_directory(SOURCE_DIR)

    if success:
        display_summary()

if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print("\n\nOperation interrupted by user.")

    except Exception as error:
        logging.exception("Unexpected application error")
        print(f"\nUnexpected error: {error}")
