"""Shared helpers for Python plugins and the connector itself.

The functions in this module produce Prometheus text exposition format.
Two rules of that format are handled here so plugin authors do not have to:

* ``# HELP`` / ``# TYPE`` may appear only once per metric name, followed by
  all samples of that metric.
* Label values and help texts must be escaped.
"""

import re
from typing import Mapping, NamedTuple, Optional, Sequence

METRIC_NAME_RE = re.compile(r"^[a-zA-Z_:][a-zA-Z0-9_:]*$")
LABEL_NAME_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
VALID_TYPES = ("counter", "gauge", "histogram", "summary", "untyped")


class Sample(NamedTuple):
    """One metric sample (a single line of values in the output)."""

    name: str
    help_text: str
    type_text: str
    value: float
    labels: Optional[Mapping[str, str]] = None


def escape_label_value(value: object) -> str:
    """Escape backslash, double quote and newline in a label value."""
    return str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def escape_help(text: str) -> str:
    """Escape backslash and newline in a HELP text."""
    return text.replace("\\", "\\\\").replace("\n", "\\n")


def format_metrics(plugin_name: str, samples: Sequence[Sample]) -> str:
    """Format samples as Prometheus text.

    Samples that share a metric name are grouped under a single
    ``# HELP`` / ``# TYPE`` header. The order of first appearance is kept.

    Args:
        plugin_name: Name shown in the HELP text for traceability.
        samples: The samples to format.

    Returns:
        The formatted text without a trailing newline (empty if no samples).
    """
    groups: dict = {}
    for sample in samples:
        groups.setdefault(sample.name, []).append(sample)

    lines = []
    for name, group in groups.items():
        first = group[0]
        help_text = escape_help(f"[Custom Exporter | Plugin: {plugin_name}] {first.help_text}")
        lines.append(f"# HELP {name} {help_text}")
        lines.append(f"# TYPE {name} {first.type_text}")
        for sample in group:
            lines.append(f"{name}{_format_labels(sample.labels)} {sample.value}")
    return "\n".join(lines)


def format_metric(plugin_name, name, help_text, type_text, value, labels=None) -> str:
    """Format a single metric (header plus one sample).

    Convenience wrapper around :func:`format_metrics`.
    """
    return format_metrics(plugin_name, [Sample(name, help_text, type_text, value, labels)])


def _format_labels(labels: Optional[Mapping[str, str]]) -> str:
    """Return ``{k="v",...}`` or an empty string when there are no labels."""
    if not labels:
        return ""
    return "{" + ",".join(f'{k}="{escape_label_value(v)}"' for k, v in labels.items()) + "}"
