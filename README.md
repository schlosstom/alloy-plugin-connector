# Custom Plugin Exporter for Grafana Alloy

This project provides a lightweight HTTP interface that acts as a bridge between local scripts/tools and Grafana Alloy for scraping custom metrics.

## Setup & Execution

The exporter automatically detects and sets up the required environment on the first run.

1. **Running the Exporter**:
   Simply execute the script:
   ```bash
   python3 custom_exporter.py
   ```
   If the required `venv` for `libvirt-python` is missing, the script will automatically invoke `./plugins/libvirt/setup.sh` to install dependencies.

## Creating Plugins

Plugins are located in the `plugins/` directory.
- **Shell Scripts**: Must be executable (`chmod +x`) and output metrics in Prometheus format.
- **Python Scripts**: Must end in `.py`, be executable (`chmod +x`), and output metrics in Prometheus format (or JSON, which is automatically converted). These will be executed using the automatically managed virtual environment.
