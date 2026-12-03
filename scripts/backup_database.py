
from pathlib import Path
from datetime import datetime
import sqlite3
import subprocess
import sys

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKUP_DIR = PROJECT_ROOT / "backups"

# Docker configuration
CONTAINER_NAME = "medstock-container"
DATABASE_PATH = "/app/instance/medstock.db"
TEMP_BACKUP_PATH = "/tmp/medstock_backup.db"


def run_command(command):
    subprocess.run(command, check=True)


def create_backup():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"medstock_backup_{timestamp}.db"

    print("Starting MedStock database backup...")

    # Create a consistent SQLite backup inside Docker
    backup_code = (
        "import sqlite3; "
        f"src = sqlite3.connect('{DATABASE_PATH}'); "
        f"dst = sqlite3.connect('{TEMP_BACKUP_PATH}'); "
        "src.backup(dst); "
        "dst.close(); "
        "src.close(); "
        "print('Docker database backup created successfully')"
    )

    run_command([
        "docker", "exec", CONTAINER_NAME,
        "python", "-c", backup_code
    ])

    # Copy backup from Docker to local project
    run_command([
        "docker", "cp",
        f"{CONTAINER_NAME}:{TEMP_BACKUP_PATH}",
        str(backup_file)
    ])

    # Verify backup integrity and record counts
    with sqlite3.connect(
        f"file:{backup_file}?mode=ro", uri=True
    ) as connection:

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        products = connection.execute(
            "SELECT COUNT(*) FROM medicine"
        ).fetchone()[0]

        users = connection.execute(
            "SELECT COUNT(*) FROM user"
        ).fetchone()[0]

        transactions = connection.execute(
            "SELECT COUNT(*) FROM stock_transaction"
        ).fetchone()[0]

    if integrity != "ok":
        raise RuntimeError("Backup integrity verification failed!")

    print("\nBackup completed successfully!")
    print(f"File: {backup_file}")
    print(f"Integrity: {integrity}")
    print(f"Products: {products}")
    print(f"Users: {users}")
    print(f"Transactions: {transactions}")


if __name__ == "__main__":
    try:
        create_backup()
    except Exception as error:
        print(f"\nBackup failed: {error}")
        sys.exit(1)
