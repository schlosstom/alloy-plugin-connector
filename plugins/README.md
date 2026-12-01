# Plugin Development Guide

This directory contains executable plugins for the Custom Exporter. The exporter automatically discovers and runs any executable file ending with the `.plugin` extension.

## Plugin Requirements

1. **Naming**: Files must have the `.plugin` extension (e.g., `my_metric.plugin`).
2. **Permissions**: Files must be executable (`chmod +x <filename>.plugin`).
3. **Independence**: Plugins are responsible for their own dependencies (e.g., creating a local `venv` if necessary).
4. **Output**: Plugins must output metrics to `stdout` in either the **Prometheus Exposition Format** (text) or **JSON**. The exporter automatically detects the format.

## Plugin Data Formats

*   **Prometheus Text Format**: Use `utils.py` (Python) or `utils.sh` (Shell) for strict compliance and consistent metadata.
*   **JSON Format**: If a plugin outputs JSON, the exporter will automatically convert it to Prometheus format. 
    *   *JSON Example*: `[{"name": "my_metric", "help_text": "...", "type_text": "gauge", "value": 42}]`

## Utility Libraries (Best Practice)

To ensure consistent formatting and reduce boilerplate, we strongly recommend using the shared utility libraries. They automatically inject plugin context into the metric HELP text and enforce strict ordering of metadata.

### Python Plugins
Import the helper function in your `.plugin` script:
```python
from utils import format_metric
# ...
# format_metric(plugin_name, name, help_text, type_text, value, labels=None)
print(format_metric('my_plugin', 'metric_name', 'Description', 'gauge', value, {'label': 'val'}))
```

### Shell Plugins
Source the utility script in your `.plugin` script:
```bash
#!/bin/bash
source "$(dirname "$0")/../utils.sh"

# ...
# format_metric plugin_name name help_text type_text value labels
echo "$(format_metric "my_plugin" "metric_name" "Description" "gauge" "value" 'label="val"')"
```

## Directly Writing to stdout (Without Shared Lib)
While the utility libraries are recommended, plugins can also write directly to `stdout` without them. **If you do this, you must ensure strict Prometheus compliance**:
1. You **must** output `# HELP` and `# TYPE` for every metric.
2. The metadata **must** immediately precede the metric value.
3. You should manually include the `[Custom Exporter | Plugin: <name>]` prefix in your HELP text to maintain traceability.

---

## Example Plugin: `system_load.plugin`

Below is an example of a simple Bash plugin (`plugins/system_load.plugin`) that uses the shared utility library:

```bash
#!/bin/bash
# Load utility library
source "$(dirname "$0")/utils.sh"

# Get the load average from /proc/loadavg
load=$(cat /proc/loadavg | awk '{print $1}')

# Print metric using utility
echo "$(format_metric "system" "system_load_average_1m" "Load average over the last 1 minute" "gauge" "$load")"
```

After saving this file, make it executable:
```bash
chmod +x plugins/system_load.plugin
```

The exporter will now automatically include `system_load_average_1m` in its output.
