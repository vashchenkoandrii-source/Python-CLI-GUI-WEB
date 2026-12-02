import json
import shutil
import zipfile
from pathlib import Path
from datetime import datetime
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
BACKUP_DIR = BASE_DIR / "backups"
FILEPATH = DATA_DIR / "Hello.json"
def initialize():
    """Створює необхідні папки та файл."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    if not FILEPATH.exists():
        with open(FILEPATH, "w", encoding="utf-8") as file:
            json.dump([], file)
def get_todos():
    """Зчитує завдання з JSON-файлу."""
    initialize()
    try:
        with open(FILEPATH, "r", encoding="utf-8") as file:
            todos = json.load(file)
        if isinstance(todos, list):
            return todos
        return []
    except (json.JSONDecodeError, OSError):
        return []
def write_todos(todos):
    """Зберігає завдання у JSON-файл."""
    initialize()
    with open(FILEPATH, "w", encoding="utf-8") as file:
        json.dump(
            todos,
            file,
            ensure_ascii=False,
            indent=4
        )
def backup_todos():
    """Створює резервну копію JSON-файлу."""
    initialize()
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_path = BACKUP_DIR / f"Hello_backup_{timestamp}.json"
    shutil.copy2(FILEPATH, backup_path)
    return backup_path
def make_archive():
    """Створює ZIP-архів резервної копії."""
    initialize()
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    archive_path = BACKUP_DIR / f"TaskHub_archive_{timestamp}.zip"
    with zipfile.ZipFile(
        archive_path,
        "w",
        zipfile.ZIP_DEFLATED
    ) as archive:
        archive.write(
            FILEPATH,
            arcname="Hello.json"
        )
    return archive_path