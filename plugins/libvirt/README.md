# Libvirt Metrics Plugin

This plugin collects metrics from libvirt domains.

## Collected Metrics

### Per-Domain Metrics
| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `libvirt_domain_memory_bytes` | Gauge | Current memory assigned to the domain in bytes. |
| `libvirt_domain_vcpu_count` | Gauge | Number of virtual CPUs assigned to the domain. |
| `libvirt_domain_state` | Gauge | State of the domain (e.g., 1 = running). |

### Disk I/O Metrics (Running Domains Only)
Each metric includes the labels `{domain="<name>", device="<device>"}`.

| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `libvirt_domain_disk_read_bytes` | Counter | Total bytes read from the disk device. |
| `libvirt_domain_disk_write_bytes` | Counter | Total bytes written to the disk device. |
| `libvirt_domain_disk_read_reqs` | Counter | Number of read requests to the disk device. |
| `libvirt_domain_disk_write_reqs` | Counter | Number of write requests to the disk device. |
