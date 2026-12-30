"""Turns raw plugin output (JSON or Prometheus text) into valid Prometheus text.

Invalid input is dropped and reported through the ``logging`` module, so one
broken metric never takes down the output of the whole plugin.
"""

import json
import logging
import re
import sys
from pathlib import Path
from typing import Iterable, List

# The shared helpers live next to the plugins so plugin authors can import them too.
sys.path.insert(0, str(Path(__file__).parent / "plugins"))
from utils import (  # noqa: E402
    LABEL_NAME_RE,
    METRIC_NAME_RE,
    VALID_TYPES,
    Sample,
    format_metrics,
)

log = logging.getLogger(__name__)

# <name>[{labels}] <value> [timestamp]
SAMPLE_LINE_RE = re.compile(
    r"^(?P<name>[a-zA-Z_:][a-zA-Z0-9_:]*)(?P<labels>\{.*\})?\s+(?P<value>\S+)(?:\s+-?\d+)?$"
)


def process_plugin_output(output: str, plugin_name: str = "plugin") -> str:
    """Convert plugin output to valid Prometheus text.

    The format is detected automatically: a JSON list/object is converted,
    everything else is treated as Prometheus text and filtered line by line.

    Args:
        output: Stripped stdout of the plugin.
        plugin_name: Name used in the HELP text and in log messages.

    Returns:
        Prometheus text (empty string if nothing valid was found).
    """
    try:
        data = json.loads(output)
    except json.JSONDecodeError:
        data = None

    if isinstance(data, (list, dict)):
        return format_json_to_prometheus(data, plugin_name)
    return filter_prometheus_text(output, plugin_name)


def format_json_to_prometheus(data, plugin_name: str) -> str:
    """Convert a JSON object or list of objects to Prometheus text.

    Invalid entries are skipped with a warning. See
    ``plugins/json_format_specification.md`` for the expected fields.
    """
    items = [data] if isinstance(data, dict) else data
    samples: List[Sample] = []
    for item in items:
        sample = _json_item_to_sample(item)
        if sample is None:
            log.warning("%s: skipping invalid JSON metric: %r", plugin_name, item)
        else:
            samples.append(sample)
    return format_metrics(plugin_name, samples)


def filter_prometheus_text(output: str, plugin_name: str = "plugin") -> str:
    """Keep only valid comment and sample lines, warn about the rest.

    Repeated ``# HELP`` / ``# TYPE`` lines for the same metric are removed.
    """
    valid_lines = []
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#") or _is_valid_sample_line(line):
            valid_lines.append(line)
        else:
            log.warning("%s: dropping invalid line: %r", plugin_name, line)
    return "\n".join(drop_duplicate_metadata(valid_lines))


def drop_duplicate_metadata(lines: Iterable[str]) -> List[str]:
    """Remove ``# HELP`` / ``# TYPE`` lines whose metric already has one."""
    seen = set()
    result = []
    for line in lines:
        parts = line.split(None, 3)
        if len(parts) >= 3 and parts[0] == "#" and parts[1] in ("HELP", "TYPE"):
            key = (parts[1], parts[2])
            if key in seen:
                continue
            seen.add(key)
        result.append(line)
    return result


def _is_valid_sample_line(line: str) -> bool:
    """Return True if the line looks like ``name{labels} value [timestamp]``."""
    match = SAMPLE_LINE_RE.match(line)
    if not match:
        return False
    try:
        float(match.group("value"))  # also accepts NaN, +Inf, -Inf
    except ValueError:
        return False
    return True


def _json_item_to_sample(item):
    """Validate one JSON metric and return a Sample, or None if it is invalid."""
    if not isinstance(item, dict):
        return None

    name = item.get("name")
    value = item.get("value")
    type_text = item.get("type_text", "gauge")
    labels = item.get("labels")

    if not isinstance(name, str) or not METRIC_NAME_RE.match(name):
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if type_text not in VALID_TYPES:
        return None
    if labels is not None:
        if not isinstance(labels, dict) or not all(
            isinstance(k, str) and LABEL_NAME_RE.match(k) for k in labels
        ):
            return None

    return Sample(name, str(item.get("help_text", "")), type_text, value, labels)
