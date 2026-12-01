# Plugin Development Guide

This directory contains executable plugins for the Custom Exporter. The exporter automatically discovers and runs any executable file ending with the `.plugin` extension.

## Plugin Requirements

1. **Naming**: Files must have the `.plugin` extension (e.g., `my_metric.plugin`).
2. **Permissions**: Files must be executable (`chmod +x <filename>.plugin`).
3. **Independence**: Plugins are responsible for their own dependencies (e.g., creating a local `venv` if necessary).
4. **Output**: Plugins must output metrics to `stdout` in the **Prometheus Exposition Format**.

## Utility Libraries

To ensure consistent formatting and reduce boilerplate, you can use shared utility libraries. Using these ensures that metrics are strictly compliant with the Prometheus format.

### Python Plugins
Import the helper function in your `.plugin` script:
```python
from utils import print_metric
# ...
# Simple metric
print_metric('metric_name', 'Description', 'gauge', value, {'label': 'val'})

# Multiple labels
print_metric('disk_read', 'Bytes read', 'counter', 12345, {'domain': 'vm1', 'device': 'vda'})
```

### Shell Plugins
Source the utility script in your `.plugin` script:
```bash
#!/bin/bash
source "$(dirname "$0")/../utils.sh"

# ...
# Simple metric
print_metric "metric_name" "Description" "gauge" "value" 'label="val"'

# Multiple labels
# Note: Join pairs with commas, all within one quoted string
print_metric "disk_read" "Bytes read" "counter" "12345" 'domain="vm1",device="vda"'
```

---

## Example Plugin: `system_load.plugin`

Below is a simple Bash script example that you can save as `plugins/system_load.plugin`:

```bash
#!/bin/bash
# Load utility library
source "$(dirname "$0")/utils.sh"

# Get the load average from /proc/loadavg
load=$(cat /proc/loadavg | awk '{print $1}')

# Print metric using utility
print_metric "system_load_average_1m" "Load average over the last 1 minute" "gauge" "$load"
```

After saving this file, make it executable:
```bash
chmod +x plugins/system_load.plugin
```

The exporter will now automatically include `system_load_average_1m` in its output.
