
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck
from config import load_config


PROJECT_DIR = Path(__file__).resolve().parent
HISTORY_PATH = PROJECT_DIR / "history.json"

COLOURS = {
    "OK": "\033[92m",      # Green
    "WARN": "\033[93m",    # Yellow
    "FAIL": "\033[91m",    # Red
}
RESET = "\033[0m"


def build_checks(config):
    """Create check objects from the configuration."""
    folders = config["folders_to_watch"]

    return [
        DiskSpaceCheck(
            config["disk_path"],
            config["min_free_percent"],
            config["fail_free_percent"],
        ),
        FolderSizeCheck(
            folders,
            config["max_folder_mb"],
            config["fail_folder_mb"],
        ),
        LargeFileCheck(
            folders,
            config["max_file_mb"],
            config["fail_file_mb"],
        ),
    ]


def load_history():
    if not HISTORY_PATH.exists():
        return []

    try:
        with HISTORY_PATH.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        print("Warning: history.json could not be read. Starting a new history.")
        return []


def save_run(results):
    history = load_history()
    history.append({
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "results": results,
    })

    # Keep only the latest 50 complete monitoring runs.
    history = history[-50:]

    with HISTORY_PATH.open("w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)


def print_results(results):
    # Helps ANSI colours work in many Windows terminals.
    if os.name == "nt":
        os.system("")

    print("\n========== PySentinel System Monitor ==========")
    for result in results:
        status = result["status"]
        colour = COLOURS.get(status, "")
        print(
            f"{colour}[{status:<4}]{RESET} "
            f"{result['name']}: {result['detail']}"
        )
    print("===============================================\n")


def show_summary():
    history = load_history()

    if not history:
        print("No monitoring history found. Run the monitor first.")
        return

    failure_counts = {}
    warning_counts = {}
    check_names = set()

    for run in history:
        for result in run.get("results", []):
            name = result.get("name", "Unknown Check")
            status = result.get("status")
            check_names.add(name)

            if status == "FAIL":
                failure_counts[name] = failure_counts.get(name, 0) + 1
            elif status == "WARN":
                warning_counts[name] = warning_counts.get(name, 0) + 1

    print("\n========== PySentinel History Summary ==========")
    print(f"Runs stored: {len(history)} (maximum 50)")
    print(f"{'Check':<20} {'FAIL count':>12} {'WARN count':>12}")
    print("-" * 46)

    for name in sorted(check_names):
        print(
            f"{name:<20} "
            f"{failure_counts.get(name, 0):>12} "
            f"{warning_counts.get(name, 0):>12}"
        )

    print("================================================\n")


def main():
    parser = argparse.ArgumentParser(
        description="PySentinel configurable system monitor"
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show failure and warning counts from saved history",
    )
    args = parser.parse_args()

    if args.summary:
        show_summary()
        return

    try:
        config = load_config()
        checks = build_checks(config)

        results = []
        for check in checks:
            try:
                result = check.run()
            except Exception as error:
                # Keep the same result dictionary shape even if a check errors.
                result = {
                    "name": check.name,
                    "status": "FAIL",
                    "detail": f"Check could not complete: {error}",
                }
            results.append(result)

        print_results(results)
        save_run(results)

        if any(result["status"] == "FAIL" for result in results):
            raise SystemExit(1)

    except (FileNotFoundError, ValueError, json.JSONDecodeError) as error:
        print(f"Configuration error: {error}")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
