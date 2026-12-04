# Alloy Plugin Connector

**Hackweek 2026 Proof of Concept (POC)**

Grafana Alloy already has many built-in exporters. However, numerous standalone exporters are available on platforms like GitHub that typically rely on third-party binaries to collect and format metrics over individual ports. Because these exporters come from disparate projects and sources, they are sometimes unmaintained.

The idea is to encapsulate these third-party binaries into plugins and wrap them in a small script for Alloy. This exposes just a single local HTTP port that Alloy can easily scrape.

### Goals
Grafana Alloy Data Gatherer Plugin should be a lightweight central collection point that gathers status information from your own local checks and bundles them for Grafana Alloy.

## Overview

The exporter is designed to be modular and secure, dynamically executing plugins from the `plugins/` directory and returning metrics in the Prometheus exposition format.

## Execution Rules

*   **Plugin Discovery**: The exporter automatically discovers and executes any file within the `plugins/` directory (and its subdirectories) that ends with the **`.plugin`** extension.
*   **Permissions**: Files must have the executable flag set (`chmod +x <filename>.plugin`).
*   **Neutrality & Strictness**: The exporter runs any executable script (Python, Bash, etc.) based on its shebang line. However, it strictly enforces the Prometheus format. If a script outputs a line that is not a valid Prometheus metric (or comment), the exporter will filter out that line and show a warning in the logs.

## Plugin Setup & Best Practices

Plugins should be modular and independent. We recommend creating a dedicated subdirectory for each complex plugin.

### 1. Isolated Environments (Recommended)
If a plugin requires external dependencies (e.g., `libvirt-python`), isolate them within the plugin's directory using a virtual environment:

```text
plugins/
  my_plugin/
    my_plugin.plugin   # The executable script
    setup.sh           # Script to create venv and install dependencies
    venv/              # The isolated virtual environment
```

Your `setup.sh` should create the `venv` locally. Your `my_plugin.plugin` should ensure the environment is ready before running.

### 2. Utility Libraries
To ensure Prometheus format compliance and reduce code duplication, use the provided shared libraries:

*   **Python**: Import `print_metric` from `plugins/utils.py`.
*   **Shell**: Source `plugins/utils.sh`.

See `plugins/README.md` for detailed usage examples of these utility libraries and how to implement labels (`key="value"`).

## Plugin Data Formats

Plugins can output metrics in one of two formats, which the exporter automatically detects:

1. **Prometheus Text Format (Recommended)**: Use `utils.py` (Python) or `utils.sh` (Shell) for strict performance and consistent metadata compliance.
2. **JSON Format**: If a plugin outputs JSON, the exporter converts it to the Prometheus format automatically. See [JSON Plugin Format Specification](plugins/json_format_specification.md) for details.

## Running the Exporter

Simply execute the main script:
```bash
python3 alloy_plugin_connector.py
```
The exporter will start an HTTP server on `http://127.0.0.1:8000/metrics`.

## Grafana Alloy Configuration

Grafana Alloy controls the data collection frequency. When Alloy scrapes the `/metrics` endpoint, the exporter triggers all `.plugin` scripts in the `plugins/` directory.

### Scrape Interval & Performance
* **Timing**: Every time Alloy scrapes the exporter, the exporter runs all plugins. If you set a `scrape_interval` of `15s` in Alloy, your plugins will run every 15 seconds.
* **Performance**: Ensure your `scrape_interval` is significantly longer than the total execution time of all your plugins. If plugins take longer than the scrape interval to complete, you will experience performance bottlenecks and overlapping executions.
* **Timeout**: The exporter has a hard-coded `CMD_TIMEOUT` (default: 5s) per plugin.

### Example Alloy Config
```hcl
prometheus.scrape "custom_plugins" {
    targets    = [{"__address__" = "127.0.0.1:8000"}]
    metrics_path = "/metrics"
    scrape_interval = "30s"
    scrape_timeout  = "10s"
    forward_to = [prometheus.remote_write.your_backend.receiver]
}
```

## Screenshots
#### Local **Alloy Plugin Connector** output via curl:
<img src="screenshot/alloy_plugin_connector_output.png" alt="curl output" width="100">

#### Metrics from the libvirt plugin example on Prometheus GUI:
<img src="screenshot/libvirt_on_prometheus.png" alt="Libvirt Prometheus output" width="100">

#### Metrics from the sap-get-process plugin example on Prometheus GUI:
<img src="screenshot/sap_process_on_prometheus.png" alt="SAP Prometheus output" width="100">

