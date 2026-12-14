#!/usr/bin/env python3
"""
PySentinel - System Health Snapshot

Reports disk usage, the selected folder's size, and its five largest files.
Each run appends one summary line to health_log.txt.

Uses only Python's standard library.
"""

import os
import shutil
from datetime import datetime


def human_size(num_bytes):
    """Convert a byte count into a readable KB, MB, or GB value."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def disk_usage(path):
    """Return total, used, and free disk space in GB for path's drive."""
    total, used, free = shutil.disk_usage(path)
    gb = 1024 ** 3
    return total / gb, used / gb, free / gb


def folder_size(path):
    """Return the total size, in bytes, of files inside a folder."""
    total_bytes = 0

    for root, _directories, filenames in os.walk(
        path, onerror=lambda _error: None
    ):
        for filename in filenames:
            file_path = os.path.join(root, filename)
            try:
                total_bytes += os.path.getsize(file_path)
            except (OSError, PermissionError):
                # Skip files that cannot be accessed.
                continue

    return total_bytes


def largest_files(path, n=5):
    """Return up to n largest files as (size_in_bytes, filepath) tuples."""
    files = []

    for root, _directories, filenames in os.walk(
        path, onerror=lambda _error: None
    ):
        for filename in filenames:
            file_path = os.path.join(root, filename)
            try:
                size = os.path.getsize(file_path)
                files.append((size, file_path))
            except (OSError, PermissionError):
                continue

    files.sort(key=lambda item: item[0], reverse=True)
    return files[:n]


def count_extensions(path):
    """Return a dictionary containing file counts grouped by extension."""
    counts = {}

    for root, _directories, filenames in os.walk(
        path, onerror=lambda _error: None
    ):
        for filename in filenames:
            extension = os.path.splitext(filename)[1].lower() or "[no extension]"
            counts[extension] = counts.get(extension, 0) + 1

    return counts


def append_log(timestamp, free_percent, scanned_folder_size, log_path):
    """Append exactly one summary line to the log file."""
    line = (
        f"{timestamp} | Free disk: {free_percent:.1f}% | "
        f"Folder size: {scanned_folder_size}\n"
    )
    with open(log_path, "a", encoding="utf-8") as log_file:
        log_file.write(line)


def main():
    print("=" * 54)
    print("                 PYSENTINEL")
    print("              SYSTEM HEALTH REPORT")
    print("=" * 54)

    entered_path = input(
        "Enter the folder path to scan (press Enter for current folder): "
    ).strip()

    scan_path = os.path.abspath(entered_path or os.getcwd())

    # Use the current folder for disk information if the entered path is invalid.
    valid_folder = os.path.isdir(scan_path)
    disk_path = scan_path if valid_folder else os.getcwd()

    if not valid_folder:
        print(f"\nSorry, this folder does not exist or is not a directory:")
        print(f"  {scan_path}")
        print("The folder scan will be skipped.")

    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")

    total_gb, used_gb, free_gb = disk_usage(disk_path)
    free_percent = (free_gb / total_gb * 100) if total_gb else 0.0

    print("\n[1] DISK USAGE")
    print(f"Total space : {total_gb:.2f} GB")
    print(f"Used space  : {used_gb:.2f} GB")
    print(f"Free space  : {free_gb:.2f} GB")
    print(f"Free percent: {free_percent:.1f}%")

    if valid_folder:
        total_folder_bytes = folder_size(scan_path)
        readable_folder_size = human_size(total_folder_bytes)

        print("\n[2] FOLDER ANALYSIS")
        print(f"Scanned folder: {scan_path}")
        print(f"Folder size   : {readable_folder_size}")

        print("\n[3] TOP 5 LARGEST FILES")
        biggest = largest_files(scan_path, 5)
        if biggest:
            for index, (size, filepath) in enumerate(biggest, start=1):
                print(f"{index}. {human_size(size):>10}  {filepath}")
        else:
            print("No accessible files found.")

        print("\n[4] FILES BY EXTENSION (STRETCH GOAL)")
        extensions = count_extensions(scan_path)
        if extensions:
            for extension, count in sorted(
                extensions.items(), key=lambda item: item[1], reverse=True
            ):
                print(f"{extension}: {count}")
        else:
            print("No files found.")
    else:
        readable_folder_size = "N/A"
        print("\n[2] FOLDER ANALYSIS")
        print("Skipped because the supplied folder is invalid.")

    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "health_log.txt")
    append_log(timestamp, free_percent, readable_folder_size, log_path)

    print("\n" + "-" * 54)
    print(f"Timestamp : {timestamp}")
    print(f"Log saved : {log_path}")
    print("Health snapshot completed.")
    print("=" * 54)


if __name__ == "__main__":
    main()
