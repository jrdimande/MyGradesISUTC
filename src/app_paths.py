import os
import sys
from pathlib import Path


def resource_path(*parts):
    bundle_root = getattr(sys, "_MEIPASS", None)
    if bundle_root:
        root = Path(bundle_root)
    else:
        root = Path(__file__).resolve().parents[1]
    return root.joinpath(*parts)


def app_data_dir():
    if not getattr(sys, "frozen", False):
        return Path(__file__).resolve().parents[1]

    if sys.platform == "win32":
        root = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        root = Path.home() / "Library" / "Application Support"
    else:
        root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return root / "MyGradesISUTC"
