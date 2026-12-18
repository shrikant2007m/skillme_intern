# PySentinel – Week 2

A configurable Python system-monitoring tool. Each check is a class and every
check returns the same result structure: `name`, `status`, and `detail`.

## Features

- Disk free-space check
- Folder-size check
- Large-file check
- JSON-based configuration
- OK / WARN / FAIL terminal output
- Saves the latest 50 monitoring runs to `history.json`
- `--summary` displays historical FAIL and WARN counts

## Requirements

- Python 3.9 or newer
- No third-party packages required

## Run the monitor

Open a terminal in this project folder:

```bash
python main.py
```

Show the history summary:

```bash
python main.py --summary
```

## Configure thresholds

Edit `config.json`. Paths are relative to the project folder unless you provide
an absolute path.

- `min_free_percent`: show WARN when free disk percentage falls below this.
- `fail_free_percent`: show FAIL when free disk percentage falls below this.
- `max_folder_mb`: show WARN when a watched folder exceeds this size.
- `fail_folder_mb`: show FAIL when a watched folder exceeds this size.
- `max_file_mb`: show WARN when a file exceeds this size.
- `fail_file_mb`: show FAIL when a file exceeds this size.
- `disk_path`: path of the disk to check.
- `folders_to_watch`: folders scanned by folder-size and large-file checks.

For each pair of thresholds, keep the FAIL threshold lower than the WARN
threshold for disk free space, and higher than the WARN threshold for folder
and file sizes.

## Test a FAIL result

For example, temporarily set `min_free_percent` to `100` and
`fail_free_percent` to `99`. Run the program. Restore the original values
after testing.

## Project files

- `checks.py`: base class and individual check classes
- `config.py`: reads and resolves configuration
- `main.py`: runs checks, prints results and manages history
- `config.json`: user-editable settings
- `history.json`: latest 50 monitoring runs
