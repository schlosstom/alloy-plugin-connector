# Custom Plugin Exporter for Grafana Alloy

This project provides a lightweight HTTP interface that acts as a bridge between local scripts/tools and Grafana Alloy for scraping custom metrics.

## Setup & Execution

The exporter automatically detects and executes any executable file located in the `plugins/` directory (recursively).

1. **Running the Exporter**:
   Simply execute the script:
   ```bash
   python3 custom_exporter.py
   ```

## Creating Plugins

Plugins are located in the `plugins/` directory.
- **Independence**: Plugins are responsible for their own dependencies. 
- **Setup**: If a plugin requires specific dependencies, it should include a mechanism (like `setup.sh`) to self-initialize them, for example by creating a local virtual environment.
- **Execution**: The exporter executes any file in `plugins/` that has the executable flag (`chmod +x`) set. It expects valid Prometheus metrics format on stdout.
