#!/bin/bash
# Setup script to create a virtual environment and install libvirt-python

set -e

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created."
fi

# Activate venv and install dependencies
source venv/bin/activate
pip install --upgrade pip
pip install libvirt-python

echo "Dependencies installed successfully."
