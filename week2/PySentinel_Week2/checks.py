
import os
import shutil
from abc import ABC, abstractmethod


class Check(ABC):
    """Base class shared by every system check."""

    def __init__(self, name):
        self.name = name

    @abstractmethod
    def run(self):
        """Return a dictionary with name, status and detail."""
        raise NotImplementedError

    def result(self, status, detail):
        return {
            "name": self.name,
            "status": status,
            "detail": str(detail)
        }


class DiskSpaceCheck(Check):
    def __init__(self, path, min_free_percent, fail_free_percent):
        super().__init__("Disk Space")
        self.path = path
        self.min_free_percent = float(min_free_percent)
        self.fail_free_percent = float(fail_free_percent)

    def run(self):
        usage = shutil.disk_usage(self.path)
        free_percent = (usage.free / usage.total) * 100

        detail = (
            f"{free_percent:.1f}% free "
            f"({usage.free / (1024 ** 3):.2f} GB available)"
        )

        if free_percent < self.fail_free_percent:
            return self.result("FAIL", detail)
        if free_percent < self.min_free_percent:
            return self.result("WARN", detail)
        return self.result("OK", detail)


class FolderSizeCheck(Check):
    def __init__(self, folders, max_folder_mb, fail_folder_mb):
        super().__init__("Folder Size")
        self.folders = folders
        self.max_folder_mb = float(max_folder_mb)
        self.fail_folder_mb = float(fail_folder_mb)

    @staticmethod
    def get_folder_size(folder):
        total = 0
        for root, dirs, files in os.walk(folder):
            # Avoid scanning common virtual environments and Git internals.
            dirs[:] = [
                d for d in dirs
                if d not in {".git", ".venv", "venv", "__pycache__"}
            ]
            for filename in files:
                path = os.path.join(root, filename)
                try:
                    total += os.path.getsize(path)
                except (OSError, PermissionError):
                    continue
        return total

    def run(self):
        if not self.folders:
            return self.result("WARN", "No folders are configured.")

        results = []
        overall_status = "OK"

        for folder in self.folders:
            if not os.path.isdir(folder):
                results.append(f"{folder}: folder not found")
                if overall_status == "OK":
                    overall_status = "WARN"
                continue

            size_mb = self.get_folder_size(folder) / (1024 ** 2)
            results.append(f"{folder}: {size_mb:.2f} MB")

            if size_mb > self.fail_folder_mb:
                overall_status = "FAIL"
            elif size_mb > self.max_folder_mb and overall_status != "FAIL":
                overall_status = "WARN"

        return self.result(overall_status, "; ".join(results))


class LargeFileCheck(Check):
    def __init__(self, folders, max_file_mb, fail_file_mb):
        super().__init__("Large File")
        self.folders = folders
        self.max_file_mb = float(max_file_mb)
        self.fail_file_mb = float(fail_file_mb)

    def run(self):
        large_files = []
        status = "OK"

        for folder in self.folders:
            if not os.path.isdir(folder):
                continue

            for root, dirs, files in os.walk(folder):
                dirs[:] = [
                    d for d in dirs
                    if d not in {".git", ".venv", "venv", "__pycache__"}
                ]
                for filename in files:
                    path = os.path.join(root, filename)
                    try:
                        size_mb = os.path.getsize(path) / (1024 ** 2)
                    except (OSError, PermissionError):
                        continue

                    if size_mb > self.max_file_mb:
                        large_files.append((path, size_mb))
                        if size_mb > self.fail_file_mb:
                            status = "FAIL"
                        elif status != "FAIL":
                            status = "WARN"

        if not large_files:
            return self.result("OK", f"No files larger than {self.max_file_mb:.1f} MB.")

        # Show up to five files so terminal output stays readable.
        details = [
            f"{path} ({size:.2f} MB)"
            for path, size in sorted(large_files, key=lambda item: item[1], reverse=True)[:5]
        ]
        extra = len(large_files) - len(details)
        detail = "; ".join(details)
        if extra > 0:
            detail += f"; and {extra} more"
        return self.result(status, detail)
