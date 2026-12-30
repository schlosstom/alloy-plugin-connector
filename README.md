# Alloy Plugin Connector

**Hackweek 2026 Proof of Concept (POC)**

Grafana Alloy already has many built-in exporters. However, numerous standalone exporters are available on platforms like GitHub that typically rely on third-party binaries to collect and format metrics over individual ports. Because these exporters come from disparate projects and sources, they are sometimes unmaintained.

The idea is to encapsulate these third-party binaries into plugins and wrap them in a small script for Alloy. This exposes just a single local HTTP port that Alloy can easily scrape.

### Goals
Grafana Alloy Data Gatherer Plugin should be a lightweight central collection point that gathers status information from your own local checks and bundles them for Grafana Alloy.

## Overview

The connector is designed to be modular, dynamically executing plugins from the `plugins/` directory and returning metrics in the Prometheus exposition format.

## Requirements

* Python 3.8 or newer (standard library only)
* `bash` for shell plugins; individual plugins may need more (see their READMEs)

> **Security:** every file ending in `.plugin` that has the executable flag is run with the rights of the connector. Only put files there that you trust and restrict write access to the `plugins/` directory.

## Execution Rules

*   **Plugin Discovery**: The connector finds and runs every file in the `plugins/` directory (and its subdirectories) that ends with **`.plugin`**.
*   **Permissions**: Files must have the executable flag set (`chmod +x <filename>.plugin`). Files without it are skipped and a warning is logged.
*   **Neutrality & Strictness**: Any executable works (Python, Bash, ...), chosen by its shebang line. The connector only passes valid Prometheus lines (or valid JSON metrics) through. Invalid lines are dropped and a warning is logged.
*   **Parallel execution**: Plugins run in parallel (at most 8 at a time), each with its own timeout.
*   **Working directory and environment**: A plugin runs in its own directory. `PYTHONPATH` contains `plugins/`, so Python plugins can simply `import utils`.
*   **Failures**: A plugin that fails (non-zero exit code, timeout) contributes no metrics. The failure is logged and shown in `plugin_up`.

### Self-monitoring metrics

The connector adds these `plugin_*` metrics for every plugin:

| Metric | Description |
| :--- | :--- |
| `plugin_up{plugin="<path>"}` | `1` if the plugin ran successfully, otherwise `0`. |
| `plugin_duration_seconds{plugin="<path>"}` | Run time of the plugin in seconds. |
| `plugin_last_update_timestamp_seconds{plugin="<path>"}` | Unix time of the last successful run. Kept in memory, so it is missing until the first success after a connector restart. A plugin that fails keeps its old value, so `time() - plugin_last_update_timestamp_seconds` shows how stale the data is. |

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

Run `setup.sh` **once** before the first scrape. Do not install packages from inside the plugin: this would exceed the plugin timeout. Your plugin should exit with a clear error message if the environment is missing.

### 2. Utility Libraries
To ensure Prometheus format compliance and reduce code duplication, use the provided shared libraries:

*   **Python**: `from utils import Sample, format_metrics` (see `plugins/utils.py`).
*   **Shell**: `source plugins/utils.sh` (functions `format_metric`, `metric_header`, `metric_sample`).

Both libraries escape label values and write `# HELP` / `# TYPE` only once per metric, as Prometheus requires.

See `plugins/README.md` for detailed usage examples.

## Plugin Data Formats

Plugins can output metrics in one of two formats, which the connector automatically detects:

1. **Prometheus Text Format (Recommended)**: Use `utils.py` (Python) or `utils.sh` (Shell) for consistent metadata and strict compliance.
2. **JSON Format**: If a plugin outputs JSON, the connector converts it to the Prometheus format automatically. See [JSON Plugin Format Specification](plugins/json_format_specification.md) for details.

## Running the Connector

```bash
python3 alloy_plugin_connector.py
```
The connector starts an HTTP server on `http://127.0.0.1:8008/metrics`.

| Option | Default | Description |
| :--- | :--- | :--- |
| `--host` | `127.0.0.1` | Address to bind. |
| `--port` | `8008` | Port to listen on. |
| `--plugin-dir` | `plugins/` next to the script | Directory with the `*.plugin` files. |
| `--timeout` | `5` | Seconds a single plugin may run. |
| `-v`, `--verbose` | off | Also log plugin stderr output and HTTP requests. |

Warnings and errors (failed plugins, dropped lines) are written to stderr.

## Tests

```bash
python3 -m unittest discover tests
```

## Grafana Alloy Configuration

Grafana Alloy controls the data collection frequency. When Alloy scrapes the `/metrics` endpoint, the connector triggers all `.plugin` scripts in the `plugins/` directory.

### Scrape Interval & Performance
* **Timing**: Every time Alloy scrapes the connector, it runs all plugins. If you set a `scrape_interval` of `15s` in Alloy, your plugins will run every 15 seconds.
* **Performance**: Ensure your `scrape_interval` is significantly longer than the total execution time of all your plugins. If plugins take longer than the scrape interval to complete, you will experience performance bottlenecks and overlapping executions.
* **Timeout**: Each plugin may run for `--timeout` seconds (default: 5). Keep it below Alloy's `scrape_timeout`.

### Example Alloy Config
```hcl
prometheus.scrape "custom_plugins" {
    targets    = [{"__address__" = "127.0.0.1:8008"}]
    metrics_path = "/metrics"
    scrape_interval = "30s"
    scrape_timeout  = "10s"
    forward_to = [prometheus.remote_write.your_backend.receiver]
}
```

## Screenshots
#### Local **Alloy Plugin Connector** output via curl:
This screenshot demonstrates how easy it is to inspect the output of the Alloy Plugin Connector. A simple curl command displays the exposed metric data in a format that Grafana Alloy can easily scrape.

<kbd><img src="screenshot/alloy_plugin_connector_output.png" alt="curl output" width="800"></kbd>
## Metrics from the libvirt plugin example on Prometheus GUI:
A lightweight Python script plugin that uses the libvirt library to collect virtualization metrics and forward them to Grafana Alloy. The script outputs all gathered data in Prometheus text format. At the end of the pipeline (Alloy plugin connector - Alloy - Prometheus), the resulting metrics are available directly in Prometheus, as shown in the screenshot.

<kbd><img src="screenshot/libvirt_on_prometheus.png" alt="Libvirt Prometheus output" width="800"></kbd>

## Metrics from the sap-get-process plugin example on Prometheus GUI:
These are again the final metrics displayed directly in Prometheus, of a simple Bash plugin built around the standard SAP sapcontrol utility. By executing **sapcontrol -nr 00 -function GetProcessList**, the script retrieves the real-time status, uptime, and PID of all SAP HANA instance processes, for example:

```
04.12.2026 09:32:10
GetProcessList
OK
name, description, dispstatus, textstatus, starttime, elapsedtime, pid
hdbdaemon, HDB Daemon, GREEN, Running, 2026 12 02 09:44:17, 47:47:53, 880
hdbcompileserver, HDB Compileserver, GREEN, Running, 2026 12 02 09:45:28, 47:46:42, 1417
hdbnameserver, HDB Nameserver, GREEN, Running, 2026 12 02 09:44:17, 47:47:53, 905
hdbpreprocessor, HDB Preprocessor, GREEN, Running, 2026 12 02 09:45:28, 47:46:42, 1420
hdbwebdispatcher, HDB Web Dispatcher, GREEN, Running, 2026 12 02 09:47:17, 47:44:53, 1791
hdbindexserver, HDB Indexserver-HA0, GREEN, Running, 2026 12 02 09:45:29, 47:46:41, 1460
hdbxsengine, HDB XSEngine-HA0, GREEN, Running, 2026 12 02 09:45:29, 47:46:41, 1463
```


The plugin parses this output into monitoring metrics.

<kbd><img src="screenshot/sap_process_on_prometheus.png" alt="SAP Prometheus output" width="800"></kbd>

