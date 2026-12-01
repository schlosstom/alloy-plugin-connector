#!/bin/bash
# Shared utility library for shell plugins

format_metric() {
    local plugin_name="$1"
    local name="$2"
    local help_text="$3"
    local type_text="$4"
    local value="$5"
    local labels="$6"

    local label_str=""
    if [ -n "$labels" ]; then
        label_str="{$labels}"
    fi

    echo -e "# HELP $name [Custom Exporter | Plugin: $plugin_name] $help_text\n# TYPE $name $type_text\n$name$label_str $value"
}
