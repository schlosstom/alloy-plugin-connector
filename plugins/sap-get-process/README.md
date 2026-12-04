# SAP Process List Plugin

This plugin monitors SAP system processes by interfacing with the `sapcontrol` command-line tool. It outputs metrics in a JSON format compatible with the system's plugin processor.

**Note:** This is currently a Proof of Concept (PoC). There is no automatic detection for the SID or instance number yet. So far, it has only been tested with GrafHana using a hardcoded path to sapcontrol, as well as a static SID and instance number.


## Prerequisites

- **sapcontrol**: This command must be installed and available in the system's `PATH` for the user running the plugin.
- **Permissions**: The user executing the plugin must have sufficient permissions to run `sapcontrol -nr <instance_number> -function GetProcessList`.

## Metrics

The plugin exports the following metrics for each SAP process:

| Metric Name | Type | Labels | Description |
| :--- | :--- | :--- | :--- |
| `sap_process_status` | Gauge | `name`, `status` | Process status mapped to numeric value: GREEN=2, YELLOW=1, others=0. |
| `sap_process_start_timestamp` | Gauge | `name` | SAP process start time as a Unix timestamp. |
| `sap_process_elapsed_seconds` | Gauge | `name` | Elapsed time since process start in seconds. |
| `sap_process_pid` | Gauge | `name` | The process ID (PID) of the SAP process. |

## JSON Format

The plugin outputs a JSON array containing objects for each metric:

```json
[
  {
    "name": "sap_process_status",
    "help_text": "sap_process_status",
    "type_text": "gauge",
    "value": 2,
    "labels": { "name": "hdbdaemon", "status": "GREEN" }
  }
]
```

## Troubleshooting

- **"Error: sapcontrol not available ... skipping"**: Ensure `sapcontrol` is installed and reachable via the environment PATH.
- **Empty Output**: Verify the instance number (`-nr 00` in the script) is correct for your SAP environment and that the `sapcontrol` command functions correctly when executed manually.
