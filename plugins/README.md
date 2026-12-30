# Plugin Development Guide

This directory contains executable plugins for the Alloy Plugin Connector. The connector automatically discovers and runs any executable file ending with the `.plugin` extension.

## Plugin Requirements

1. **Naming**: Files must have the `.plugin` extension (e.g., `my_metric.plugin`).
2. **Permissions**: Files must be executable (`chmod +x <filename>.plugin`).
3. **Independence**: Plugins are responsible for their own dependencies (e.g., a local `venv`). Install dependencies with a separate `setup.sh`, not during a scrape.
4. **Output**: Plugins must print metrics to `stdout` in either the **Prometheus Exposition Format** (text) or **JSON**. The connector detects the format automatically.
5. **Errors**: Print problems to `stderr` and exit with a non-zero code if the plugin cannot work. The connector logs this and sets `plugin_up` to `0`. Exit with `0` and no output if the plugin is simply not applicable on this host.
6. **Runtime**: A plugin must finish within the connector's timeout (default 5 seconds).

## Plugin Data Formats

*   **Prometheus Text Format**: Use `utils.py` (Python) or `utils.sh` (Shell) for strict compliance and consistent metadata.
*   **JSON Format**: If a plugin outputs JSON, the connector converts it to Prometheus format (see [json_format_specification.md](json_format_specification.md)).
    *   *JSON Example*: `[{"name": "my_metric", "help_text": "...", "type_text": "gauge", "value": 42}]`

## Utility Libraries (Best Practice)

The shared libraries add the plugin name to the HELP text and escape label values. Prometheus allows `# HELP` and `# TYPE` only **once per metric name**, so samples of the same metric (e.g. one per VM) must be grouped under one header. The libraries do that for you.

### Python Plugins

The connector sets `PYTHONPATH` so `import utils` works. `Sample` fields: `name`, `help_text`, `type_text`, `value`, `labels` (optional dict).

```python
from utils import Sample, format_metrics

samples = [
    Sample("my_metric", "Description", "gauge", 1, {"label": "a"}),
    Sample("my_metric", "Description", "gauge", 2, {"label": "b"}),
]
print(format_metrics("my_plugin", samples))  # one HELP/TYPE header, two samples
```

For a single metric, `format_metric(plugin_name, name, help_text, type_text, value, labels=None)` is a shortcut.

### Shell Plugins

Source the utility script (adjust the relative path to your plugin's location):

```bash
#!/bin/bash
source "$(dirname "$0")/../utils.sh"   # plugin in a subdirectory
# source "$(dirname "$0")/utils.sh"    # plugin directly in plugins/

# One metric:
# format_metric plugin_name name help_text type value [labels]
format_metric "my_plugin" "metric_name" "Description" "gauge" "42" 'label="val"'

# Several samples of one metric: header once, then every sample
metric_header "my_plugin" "queue_size" "Items per queue" "gauge"
metric_sample "queue_size" 3 "queue=\"$(escape_label_value "$q1")\""
metric_sample "queue_size" 7 "queue=\"$(escape_label_value "$q2")\""
```

## Directly Writing to stdout (Without Shared Lib)

Plugins may also print text directly. In that case:
1. Output `# HELP` and `# TYPE` once for every metric, directly before its samples.
2. Escape `\`, `"` and newlines in label values.
3. Include the `[Custom Exporter | Plugin: <name>]` prefix in your HELP text for traceability.

Lines that are not valid Prometheus syntax are dropped by the connector (a warning is logged), and repeated HELP/TYPE lines are removed.

---

## Example Plugin: `system_load.plugin`

A simple Bash plugin (`plugins/system_load.plugin`) that uses the shared library:

```bash
#!/bin/bash
# Reports the 1-minute load average from /proc/loadavg.
source "$(dirname "$0")/utils.sh"

read -r load _ < /proc/loadavg

# Arguments: plugin_name, name, help_text, type_text, value
format_metric "system" "system_load_average_1m" "Load average over the last 1 minute" "gauge" "$load"
```

Make it executable:
```bash
chmod +x plugins/system_load.plugin
```

The connector then includes `system_load_average_1m` in its output.
