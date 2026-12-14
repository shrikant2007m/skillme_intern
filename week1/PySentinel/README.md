# PySentinel – System Health Snapshot

A beginner-friendly Python command-line tool that creates a quick computer health report. It uses only Python's standard library; no third-party packages are required.

## Features

- Reports total, used, and free disk space.
- Calculates the combined size of files in a selected folder.
- Finds the five largest files in that folder.
- Displays file sizes in readable units (B, KB, MB, GB, TB).
- Appends one timestamped summary line to `health_log.txt` every time it runs.
- Handles invalid folder paths without crashing.
- Optional stretch goal: counts files by extension.

## Requirements

- Python 3.8 or newer
- No external libraries

## Run the project

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

```bash
python monitor.py
```

4. Enter a folder path when prompted. Press Enter to scan the current folder.

On Windows, an example path is:

```text
C:\Users\YourName\Downloads
```

On Linux/macOS, an example path is:

```text
/home/yourname/Downloads
```

## Project structure

```text
PySentinel/
├── monitor.py
├── README.md
├── .gitignore
└── health_log.txt   # created automatically after the first run
```

## Example output

The values below are illustrative and will differ on each computer.

```text
======================================================
                 PYSENTINEL
              SYSTEM HEALTH REPORT
======================================================
Enter the folder path to scan (press Enter for current folder):

[1] DISK USAGE
Total space : 475.00 GB
Used space  : 280.00 GB
Free space  : 195.00 GB
Free percent: 41.1%

[2] FOLDER ANALYSIS
Scanned folder: .../Downloads
Folder size   : 2.5 GB

[3] TOP 5 LARGEST FILES
1.    1.2 GB  .../Downloads/archive.zip
2.  850.0 MB  .../Downloads/video.mp4

[4] FILES BY EXTENSION (STRETCH GOAL)
.pdf: 12
.jpg: 40

Health snapshot completed.
```

## Functions used

| Function | Purpose |
|---|---|
| `human_size(num_bytes)` | Converts bytes into readable units. |
| `disk_usage(path)` | Gets total, used, and free disk space. |
| `folder_size(path)` | Adds up file sizes under a folder using `os.walk()`. |
| `largest_files(path, n)` | Returns the `n` largest files as `(size, filepath)` tuples. |
| `count_extensions(path)` | Counts files by extension (stretch goal). |
| `append_log(...)` | Appends one summary line to the log. |
| `main()` | Runs the complete report. |

## Log format

Each run adds one line to `health_log.txt`, for example:

```text
2026-12-13 10:30:00 IST | Free disk: 41.1% | Folder size: 2.5 GB
```

The log is opened in append mode (`a`), so earlier entries are preserved.

## Notes

- Some folders and files may be protected by the operating system. Inaccessible files are skipped.
- Folder size is calculated from files the current user can access.
- Disk usage describes the drive containing the selected folder. If the entered folder is invalid, the script reports disk usage for the current working directory and logs the folder size as `N/A`.
