# SAP Process List Plugin

This plugin monitors SAP system processes with the `sapcontrol` command-line tool (`-function GetProcessList`) and prints Prometheus text.

**Note:** This is a Proof of Concept (PoC). The SID and instance number are not detected automatically; set them with environment variables. It has so far only been tested with SAP HANA.

## Configuration

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SAP_SID` | `HA0` | SAP system ID. |
| `SAP_INSTANCE_NR` | `00` | Instance number passed to `sapcontrol -nr`. |
| `SAPCONTROL` | `/usr/sap/$SAP_SID/HDB$SAP_INSTANCE_NR/exe/sapcontrol` | Full path to `sapcontrol`. |

## Prerequisites

- **sapcontrol**: Must exist at the configured path. If it does not, the plugin skips quietly (exit code 0, message on stderr).
- **Permissions**: The user running the connector must be allowed to run `sapcontrol -nr <instance_number> -function GetProcessList`.

## Metrics

| Metric Name | Type | Labels | Description |
| :--- | :--- | :--- | :--- |
| `sap_process_status` | Gauge | `name`, `status` | Process status: GREEN=2, YELLOW=1, others=0. |
| `sap_process_start_timestamp` | Gauge | `name` | Process start time as Unix timestamp. |
| `sap_process_elapsed_seconds` | Gauge | `name` | Seconds since the process was started. |
| `sap_process_info` | Gauge | `name`, `description`, `pid` | Always `1`. The PID is a label because it is not a measurement. |

> The former metric `sap_process_pid` was replaced by the `pid` label of `sap_process_info`.

## Troubleshooting

- **"sapcontrol not found at ... skipping"**: Check `SAPCONTROL` or `SAP_SID` / `SAP_INSTANCE_NR`.
- **`plugin_up` is 0**: `sapcontrol` returned an error (exit code 1 or above 4). Exit codes 0 to 4 are accepted, because `GetProcessList` uses them for the overall state (3 = all running, 4 = all stopped). Run it manually and check the message in the connector log.
- **Empty output**: Verify the instance number and that `sapcontrol -nr <nr> -function GetProcessList` works when run manually.
