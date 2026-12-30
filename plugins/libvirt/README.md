# Libvirt Metrics Plugin

This plugin collects metrics from libvirt domains.

## Setup

Run the setup script **once** before the first scrape. It creates a local `venv` and installs `libvirt-python`:

```bash
plugins/libvirt/setup.sh
```

If the `venv` is missing, the plugin exits with an error (`plugin_up` is `0`) and tells you to run the script. The user running the connector needs read access to the libvirt socket.

## Collected Metrics

### Per-Domain Metrics
| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `libvirt_domain_memory_bytes` | Gauge | Current memory assigned to the domain in bytes. |
| `libvirt_domain_vcpu_count` | Gauge | Number of virtual CPUs assigned to the domain. |
| `libvirt_domain_state` | Gauge | State of the domain (`virDomainState`: 0 nostate, 1 running, 2 blocked, 3 paused, 4 shutdown, 5 shutoff, 6 crashed, 7 pmsuspended). |
| `libvirt_domain_cpu_time_ns` | Counter | CPU time consumed by the domain in nanoseconds. |

### Disk I/O Metrics (Running Domains Only)
Each metric includes the labels `{domain="<name>", device="<device>"}`.

| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `libvirt_domain_disk_read_bytes` | Counter | Total bytes read from the disk device. |
| `libvirt_domain_disk_write_bytes` | Counter | Total bytes written to the disk device. |
| `libvirt_domain_disk_read_reqs` | Counter | Number of read requests to the disk device. |
| `libvirt_domain_disk_write_reqs` | Counter | Number of write requests to the disk device. |

### Network I/O Metrics (Running Domains Only)
Each metric includes the labels `{domain="<name>", interface="<iface>"}`.

| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `libvirt_domain_net_rx_bytes` | Counter | Bytes received over network. |
| `libvirt_domain_net_tx_bytes` | Counter | Bytes transmitted over network. |
| `libvirt_domain_net_rx_packets` | Counter | Packets received over network. |
| `libvirt_domain_net_tx_packets` | Counter | Packets transmitted over network. |

## Notes

* Disk and network metrics are only collected for running domains. Devices without statistics (e.g. an empty CD-ROM) are skipped; a warning is written to stderr (visible with `-v`).
* The output is Prometheus text; samples of the same metric share one `# HELP` / `# TYPE` header.
