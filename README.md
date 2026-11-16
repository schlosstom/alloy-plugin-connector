# Custom Plugin Exporter for Grafana Alloy

A lightweight Python HTTP exporter that bridges local CLI tools/scripts with Grafana Alloy.

> **Note:** This implementation is currently intended for initial testing purposes only.

## Features
- **Static Plugins:** Define inline commands directly in the script.
- **Dynamic Plugins:** Automatically execute executable scripts from `./plugins/`.
- **Prometheus Ready:** Exposes metrics in `text/plain; version=0.0.4` format.
- **Safe:** Implements timeouts for all command executions.

## Setup
1. Place executable scripts (e.g., `.sh`, `.py`) in the `./plugins/` directory.
2. Ensure they are executable: `chmod +x ./plugins/*.sh`
3. Run the exporter: `python3 custom_exporter.py`
4. Configure Grafana Alloy to scrape `http://127.0.0.1:8000/metrics`.

## Plugin Output Format
Scripts in the `./plugins/` directory must output metrics directly to `stdout` in the **Prometheus Exposition Format**:

```text
# HELP metric_name Description of the metric
# TYPE metric_name gauge
metric_name value
```
Ensure each metric is on a new line and follows standard Prometheus naming conventions.
