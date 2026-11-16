import os
import subprocess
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
                output_lines.append(f"# HELP {plugin['metric_name']} {plugin['help']}")
                output_lines.append(f"# TYPE {plugin['metric_name']} {plugin['type']}")
                output_lines.append(f"{plugin['metric_name']} {val}")
            except Exception as e:
                output_lines.append(f"# ERROR in inline plugin {plugin['metric_name']}: {e}")

        # 2. Execute dynamic scripts/binaries from ./plugins
        if PLUGIN_DIR.exists() and PLUGIN_DIR.is_dir():
            for script in sorted(PLUGIN_DIR.iterdir()):
                if script.is_file() and os.access(script, os.X_OK):
                    try:
                        res = subprocess.run(
                            [str(script.resolve())],
                            capture_output=True,
                            text=True,
                            timeout=CMD_TIMEOUT,
                            check=True
                        )
                        if res.stdout.strip():
                            output_lines.append(res.stdout.strip())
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
    PLUGIN_DIR.mkdir(exist_ok=True)
    server = HTTPServer((HOST, PORT), MetricsHandler)
    print(f"Custom Exporter running at http://{HOST}:{PORT}/metrics")
    server.serve_forever()
