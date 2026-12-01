import json
import sys
from pathlib import Path

# Add plugins directory to sys.path to import utils
sys.path.append(str(Path(__file__).parent / "plugins"))
from utils import format_metric

def format_json_to_prometheus(data):
    """Converts JSON list/dict to Prometheus format using the utility."""
    output = []
    # Helper to handle single item or list
    if isinstance(data, dict):
        data = [data]
    
    for item in data:
        # Map JSON fields to format_metric arguments
        plugin_name = item.get("plugin_name", "json_plugin")
        name = item.get("name")
        help_text = item.get("help_text", "")
        type_text = item.get("type_text", "gauge")
        value = item.get("value")
        labels = item.get("labels")
        
        output.append(format_metric(plugin_name, name, help_text, type_text, value, labels))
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
