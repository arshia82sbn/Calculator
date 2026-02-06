from pathlib import Path

# Project root
ROOT_DIR = Path(__file__).resolve().parent.parent.parent

# Asset paths
ASSETS_DIR = ROOT_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "logo.png"

# Database paths
DATABASE_DIR = ROOT_DIR
DATABASE_PATH = DATABASE_DIR / "calculator.db"

# UI Settings
WINDOW_TITLE = "Calculator"
WINDOW_GEOMETRY = "360x500"
APPEARANCE_MODE = "dark"
COLOR_THEME = "blue"

# History settings
MAX_HISTORY_ENTRIES = 50

# Logging settings
LOG_LEVEL = "DEBUG"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
