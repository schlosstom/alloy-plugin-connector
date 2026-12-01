#!/bin/bash
# Shared utility library for shell plugins

print_metric() {
    local plugin_name="$1"
    local name="$2"
    local help_text="$3"
    local type_text="$4"
    local value="$5"
    local labels="$6"

    echo "# HELP $name [Custom Exporter | Plugin: $plugin_name] $help_text"
    echo "# TYPE $name $type_text"
    if [ -n "$labels" ]; then
        echo "$name{$labels} $value"
    else
        echo "$name $value"
    fi
}
