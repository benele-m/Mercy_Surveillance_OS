#!/bin/bash
# Get the absolute path to the folder where this script lives
APP_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"

# Move into that directory so Python can find 'core'
cd "$APP_DIR"

# Suppression of GTK/Wayland/Locale warnings
export QT_QPA_PLATFORM=xcb
export LC_ALL=C
export PYTHONWARNINGS="ignore"

# Activate the virtual environment and run
source venv/bin/activate
python3 standalone_main.py
