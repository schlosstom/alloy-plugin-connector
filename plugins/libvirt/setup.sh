#!/bin/bash
# Creates a virtual environment in the libvirt plugin directory and installs
# its dependencies. Run this once before the first scrape.
set -e

# Directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
VENV_DIR="$DIR/venv"

# Create the virtual environment if it does not exist
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo "Virtual environment created in $VENV_DIR."
fi

# Install dependencies into the local venv
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install libvirt-python

echo "Dependencies installed successfully in $VENV_DIR."
