# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

import hashlib
import json
import os
import shutil
import time
from pathlib import Path


def calculate_sha256(file_path: Path) -> str:
    """Calculate SHA-256 cryptographic hash of a given file."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def create_backup(source_dir: Path, backup_root: Path, max_backups: int = 5) -> dict:
    """Create a timestamped archive of source configurations with checksum audit."""
    backup_root.mkdir(parents=True, exist_ok=True)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    archive_name = f"wake_backup_{timestamp}"
    archive_path = backup_root / archive_name

    zip_output = shutil.make_archive(str(archive_path), "zip", str(source_dir))
    archive_file = Path(zip_output)
    checksum = calculate_sha256(archive_file)

    meta = {
        "timestamp": timestamp,
        "archive": archive_file.name,
        "size_bytes": archive_file.stat().st_size,
        "sha256": checksum
    }

    ledger_path = backup_root / "backup_ledger.jsonl"
    with open(ledger_path, "a", encoding="utf-8") as ledger:
        ledger.write(json.dumps(meta) + "\n")

    all_zips = sorted(backup_root.glob("wake_backup_*.zip"), key=os.path.getmtime)
    while len(all_zips) > max_backups:
        oldest = all_zips.pop(0)
        try:
            oldest.unlink()
        except OSError:
            pass

    return meta


if __name__ == "__main__":
    root = Path(__file__).parent.parent
    result = create_backup(root / "src", root / "data" / "backups")
    print(f"Backup created: {result['archive']} [SHA-256: {result['sha256']}]")
