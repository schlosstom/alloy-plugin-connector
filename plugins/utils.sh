#!/bin/bash
# Shared utility library for shell plugins.
#
# Usage: source "$(dirname "$0")/utils.sh"   (adjust the path to your plugin)
#
# For a single metric use `format_metric`. For several samples of the same
# metric (e.g. one per process) print the header ONCE with `metric_header`
# and then every sample with `metric_sample`. Prometheus rejects duplicate
# HELP/TYPE lines for the same metric name.

# escape_label_value VALUE
# Escapes backslash, double quote and newline for use inside a label value.
escape_label_value() {
    local v="$1"
    v="${v//\\/\\\\}"
    v="${v//\"/\\\"}"
    v="${v//$'\n'/\\n}"
    printf '%s' "$v"
}

# escape_help TEXT
# Escapes backslash and newline for use in a HELP text.
escape_help() {
    local v="$1"
    v="${v//\\/\\\\}"
    v="${v//$'\n'/\\n}"
    printf '%s' "$v"
}

# metric_header PLUGIN_NAME NAME HELP_TEXT TYPE
# Prints the "# HELP" and "# TYPE" lines of a metric.
metric_header() {
    printf '# HELP %s [Custom Exporter | Plugin: %s] %s\n# TYPE %s %s\n' \
        "$2" "$1" "$(escape_help "$3")" "$2" "$4"
}

# metric_sample NAME VALUE [LABELS]
# Prints one sample line. LABELS is a ready-made string such as
# 'name="a",status="b"' (use escape_label_value for the values).
metric_sample() {
    local labels=""
    [ -n "${3:-}" ] && labels="{$3}"
    printf '%s%s %s\n' "$1" "$labels" "$2"
}

# format_metric PLUGIN_NAME NAME HELP_TEXT TYPE VALUE [LABELS]
# Prints header and one sample for a single metric.
format_metric() {
    metric_header "$1" "$2" "$3" "$4"
    metric_sample "$2" "$5" "${6:-}"
}
