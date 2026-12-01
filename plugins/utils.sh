#!/bin/bash
# Shared utility library for shell plugins

print_metric() {
    local name="$1"
    local help_text="$2"
    local type_text="$3"
    local value="$4"
    local labels="$5"

    echo "# HELP $name $help_text"
    echo "# TYPE $name $type_text"
    if [ -n "$labels" ]; then
        echo "$name{$labels} $value"
    else
        echo "$name $value"
    fi
}
