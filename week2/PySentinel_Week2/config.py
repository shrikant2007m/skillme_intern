
import json
from pathlib import Path


CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


def load_config():
    """Load config.json and return its contents as a dictionary."""
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "disk_path",
        "min_free_percent",
        "fail_free_percent",
        "folders_to_watch",
        "max_folder_mb",
        "fail_folder_mb",
        "max_file_mb",
        "fail_file_mb",
    ]

    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError(
            "Missing configuration setting(s): " + ", ".join(missing)
        )

    # Paths in config.json are relative to this project folder unless absolute.
    project_dir = CONFIG_PATH.parent

    def resolve(path):
        path = Path(path).expanduser()
        if not path.is_absolute():
            path = project_dir / path
        return str(path.resolve())

    config["disk_path"] = resolve(config["disk_path"])
    config["folders_to_watch"] = [
        resolve(folder) for folder in config["folders_to_watch"]
    ]

    return config
