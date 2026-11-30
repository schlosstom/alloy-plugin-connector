import os
import subprocess
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"
PORT = 8000
PLUGIN_DIR = Path("./plugins")
CMD_TIMEOUT = 5

# Static plugins / binary commands with custom parsers
INLINE_PLUGINS = [
    {
        "metric_name": "custom_disk_usage_percent",
        "type": "gauge",
        "help": "Root partition disk usage percentage",
        "command": ["df", "-h", "/"],
        "parser": lambda out: float(out.splitlines()[1].split()[4].replace("%", ""))
    }
]

def format_metric(metric):
    """Formats a dictionary into Prometheus Exposition format."""
    lines = []
    if "help" in metric:
        lines.append(f"# HELP {metric['metric_name']} {metric['help']}")
    if "type" in metric:
        lines.append(f"# TYPE {metric['metric_name']} {metric['type']}")
    
    value = metric['value']
    name = metric['metric_name']
    
    # Handle labels if present
    if "labels" in metric and metric["labels"]:
        label_str = ",".join([f'{k}="{v}"' for k, v in metric["labels"].items()])
        lines.append(f"{name}{{{label_str}}} {value}")
    else:
        lines.append(f"{name} {value}")
        
    return "\n".join(lines)

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_response(404)
            self.end_headers()
            return

        output_lines = []

        # 1. Execute static inline plugins
        for plugin in INLINE_PLUGINS:
            try:
                res = subprocess.run(
                    plugin["command"],
                    capture_output=True,
                    text=True,
                    timeout=CMD_TIMEOUT,
                    check=True
                )
                val = plugin["parser"](res.stdout)
                output_lines.append(format_metric({
                    "metric_name": plugin['metric_name'],
                    "value": val,
                    "type": plugin['type'],
                    "help": plugin['help']
                }))
            except Exception as e:
                output_lines.append(f"# ERROR in inline plugin {plugin['metric_name']}: {e}")

        # 2. Execute dynamic scripts/binaries from ./plugins (recursive)
        if PLUGIN_DIR.exists() and PLUGIN_DIR.is_dir():
            # Check for virtual environment python
            venv_python = Path("./venv/bin/python")
            
            # Use rglob('*') to find all files recursively
            for script in sorted(PLUGIN_DIR.rglob('*')):
                if script.is_file() and os.access(script, os.X_OK):
                    try:
                        cmd = [str(script.resolve())]
                        
                        # If it's a python script, use the venv python if available
                        if script.suffix == '.py' and venv_python.exists():
                            cmd = [str(venv_python.resolve()), str(script.resolve())]
                        
                        res = subprocess.run(
                            cmd,
                            capture_output=True,
                            text=True,
                            timeout=CMD_TIMEOUT,
                            check=True
                        )
                        output = res.stdout.strip()
                        if not output:
                            continue

                        # Try parsing as JSON
                        try:
                            data = json.loads(output)
                            if isinstance(data, list):
                                for item in data:
                                    output_lines.append(format_metric(item))
                            else:
                                output_lines.append(format_metric(data))
                        except json.JSONDecodeError:
                            # Fallback to raw Prometheus format
                            output_lines.append(output)
                            
                    except Exception as e:
                        output_lines.append(f"# ERROR executing {script.name}: {e}")

        response_body = "\n".join(output_lines) + "\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.end_headers()
        self.wfile.write(response_body.encode("utf-8"))

    # Suppress default console access logs on every scrape
    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    # Automatic setup of virtual environment if missing
    if not os.path.exists("venv"):
        print("Virtual environment not found. Setting up automatically...")
        try:
            subprocess.run(["./plugins/libvirt/setup.sh"], check=True)
            print("Virtual environment setup completed.")
        except subprocess.CalledProcessError as e:
            print(f"Error setting up virtual environment: {e}")
            print("Some plugins may not function correctly.")

    PLUGIN_DIR.mkdir(exist_ok=True)
    server = HTTPServer((HOST, PORT), MetricsHandler)
    print(f"Custom Exporter running at http://{HOST}:{PORT}/metrics")
    server.serve_forever()
