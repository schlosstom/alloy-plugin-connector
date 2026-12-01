import json
from utils import print_metric

def format_json_to_prometheus(data):
    """Converts JSON list/dict to Prometheus format using the utility."""
    output = []
    # Helper to handle single item or list
    if isinstance(data, dict):
        data = [data]
    
    for item in data:
        # Assuming JSON items have fields mapping to print_metric arguments
        # e.g., {"plugin_name": "...", "name": "...", "help_text": "...", "type_text": "...", "value": 0, "labels": {}}
        plugin_name = item.get("plugin_name", "json_plugin")
        name = item.get("name")
        help_text = item.get("help_text", "")
        type_text = item.get("type_text", "gauge")
        value = item.get("value")
        labels = item.get("labels")
        
        # This is a bit tricky, print_metric prints directly.
        # We might need to capture stdout or modify print_metric.
        # Let's keep it simple for now and just print from here.
        # Actually, let's just make it return the formatted string.
        # To avoid modifying utils.py again, we'll keep the logic simple here.
        output.append(f'# HELP {name} [Custom Exporter | Plugin: {plugin_name}] {help_text}')
        output.append(f'# TYPE {name} {type_text}')
        label_str = ""
        if labels:
            label_str = "{" + ",".join([f'{k}="{v}"' for k, v in labels.items()]) + "}"
        output.append(f"{name}{label_str} {value}")
    return "\n".join(output)

def process_plugin_output(output):
    """Processes plugin output (JSON or Raw Prometheus)."""
    try:
        data = json.loads(output)
        return format_json_to_prometheus(data)
    except json.JSONDecodeError:
        # Basic Prometheus syntax validation for Raw format
        valid_lines = []
        for line in output.splitlines():
            line = line.strip()
            if not line: continue
            if line.startswith('#') or ' ' in line:
                valid_lines.append(line)
        return "\n".join(valid_lines)
