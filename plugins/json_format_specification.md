# JSON Plugin Format Specification

While the native **Prometheus Exposition Format** is recommended for its performance and strict control, plugins may also output metrics in **JSON format**. The connector will automatically detect this and convert it to Prometheus metrics.

## JSON Structure

A plugin must output a JSON list of objects (or a single object). Each object represents a single metric instance and must follow this structure:

```json
[
  {
    "name": "my_metric_name",
    "help_text": "Description of the metric",
    "type_text": "gauge",
    "value": 42,
    "labels": {
      "domain": "vm1",
      "device": "vda"
    }
  }
]
```

## Field Definitions

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | string | Yes | The name of the Prometheus metric (`[a-zA-Z_:][a-zA-Z0-9_:]*`). |
| `help_text` | string | No | Description for the `# HELP` metadata. |
| `type_text` | string | No | Metric type: `gauge`, `counter`, `histogram`, `summary` or `untyped`. Defaults to `gauge`. |
| `value` | number | Yes | The numerical value of the metric. |
| `labels` | object | No | Key-value pairs representing labels. Keys must match `[a-zA-Z_][a-zA-Z0-9_]*`. |

## Validation

Entries with a missing or invalid `name`, a non-numeric `value`, an unknown `type_text` or invalid label names are skipped and a warning is logged. The remaining entries are still exported. Samples with the same `name` share one `# HELP` / `# TYPE` header (taken from the first entry).

## Important Notes

*   **Traceability**: The connector automatically prepends `[Custom Exporter | Plugin: <plugin path>]` (the path relative to `plugins/`) to the `help_text`. You do not need to include this in your JSON.
*   **Performance**: JSON parsing introduces a slight overhead. For high-frequency plugins or those with a very large number of metrics, the native **Prometheus Text Format** (using `utils.py` / `utils.sh`) is highly recommended.
