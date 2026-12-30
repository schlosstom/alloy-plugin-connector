#!/usr/bin/env python3
"""Alloy Plugin Connector.

Small HTTP server that runs every executable ``*.plugin`` file below the
plugin directory on each scrape of ``/metrics`` and returns the combined
output in Prometheus text format. Grafana Alloy only needs to scrape this
one endpoint.
"""

import argparse
import logging
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "plugins"))  # shared helpers (utils.py)

from plugin_processor import drop_duplicate_metadata, process_plugin_output  # noqa: E402
from utils import Sample, format_metrics  # noqa: E402

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8008
DEFAULT_PLUGIN_DIR = BASE_DIR / "plugins"
DEFAULT_TIMEOUT = 5  # seconds per plugin
MAX_PARALLEL_PLUGINS = 8
CONTENT_TYPE = "text/plain; version=0.0.4; charset=utf-8"

log = logging.getLogger("alloy_plugin_connector")


@dataclass
class PluginResult:
    """Outcome of one plugin run."""

    name: str  # path relative to the plugin directory
    ok: bool
    metrics: str
    duration: float  # seconds


def find_plugins(plugin_dir: Path) -> List[Path]:
    """Return all executable ``*.plugin`` files below ``plugin_dir``, sorted."""
    if not plugin_dir.is_dir():
        return []

    scripts = []
    for script in sorted(plugin_dir.rglob("*.plugin")):
        if not script.is_file():
            continue
        if not os.access(script, os.X_OK):
            log.warning("Ignoring %s: missing executable flag (chmod +x)", script)
            continue
        scripts.append(script)
    return scripts


def run_plugin(script: Path, plugin_dir: Path, timeout: float) -> PluginResult:
    """Run one plugin and return its processed output.

    Failures (non-zero exit, timeout, missing interpreter) are logged and
    reported as ``ok=False`` with empty metrics.
    """
    name = script.relative_to(plugin_dir).as_posix()
    start = time.monotonic()
    metrics = ""
    ok = False

    # Python plugins can ``import utils`` without touching sys.path.
    env = dict(os.environ, PYTHONPATH=str(BASE_DIR / "plugins"))
    try:
        res = subprocess.run(
            [str(script.resolve())],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=True,
            cwd=script.parent,
            env=env,
        )
        if res.stderr.strip():
            log.info("%s wrote to stderr: %s", name, res.stderr.strip())
        metrics = process_plugin_output(res.stdout.strip(), name)
        ok = True
    except subprocess.TimeoutExpired:
        log.error("%s timed out after %ss", name, timeout)
    except subprocess.CalledProcessError as e:
        log.error("%s exited with code %d: %s", name, e.returncode, (e.stderr or "").strip())
    except OSError as e:
        log.error("%s could not be started: %s", name, e)

    return PluginResult(name, ok, metrics, time.monotonic() - start)


# Unix time of the last successful run per plugin (kept across scrapes).
_last_success: dict = {}


def collect_metrics(plugin_dir: Path, timeout: float) -> str:
    """Run all plugins in parallel and build the full ``/metrics`` body.

    Besides the plugin metrics, self-monitoring metrics are added:
    ``plugin_up`` (1 = success), ``plugin_duration_seconds`` and
    ``plugin_last_update_timestamp_seconds`` (last successful run).
    """
    scripts = find_plugins(plugin_dir)
    results: List[PluginResult] = []
    if scripts:
        workers = min(len(scripts), MAX_PARALLEL_PLUGINS)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda s: run_plugin(s, plugin_dir, timeout), scripts))

    status = []
    now = time.time()
    for r in results:
        labels = {"plugin": r.name}
        if r.ok:
            _last_success[r.name] = now
        status.append(Sample("plugin_up", "1 if the plugin ran successfully", "gauge", int(r.ok), labels))
        status.append(Sample("plugin_duration_seconds", "Plugin run time in seconds", "gauge", round(r.duration, 3), labels))
        if r.name in _last_success:
            status.append(Sample("plugin_last_update_timestamp_seconds", "Unix time of the last successful plugin run", "gauge", round(_last_success[r.name], 3), labels))

    # Group the status metrics so each gets a single HELP/TYPE header.
    order = ["plugin_up", "plugin_duration_seconds", "plugin_last_update_timestamp_seconds"]
    status.sort(key=lambda s: order.index(s.name))
    parts = [r.metrics for r in results if r.metrics]
    parts.append(format_metrics("connector", status))

    body = "\n".join(drop_duplicate_metadata("\n".join(parts).splitlines()))
    return body + "\n"


def make_handler(plugin_dir: Path, timeout: float):
    """Create a request handler class bound to the given configuration."""

    class MetricsHandler(BaseHTTPRequestHandler):
        """Serves ``GET /metrics``; everything else is a 404."""

        def do_GET(self):
            if self.path != "/metrics":
                self.send_error(404)
                return

            body = collect_metrics(plugin_dir, timeout).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", CONTENT_TYPE)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            """Send access logs to the debug log instead of stderr."""
            log.debug(fmt, *args)

    return MetricsHandler


def parse_args() -> argparse.Namespace:
    """Parse command line options."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--host", default=DEFAULT_HOST, help="address to bind (default: %(default)s)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="port to listen on (default: %(default)s)")
    parser.add_argument("--plugin-dir", type=Path, default=DEFAULT_PLUGIN_DIR, help="directory with *.plugin files (default: %(default)s)")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="seconds per plugin (default: %(default)s)")
    parser.add_argument("-v", "--verbose", action="store_true", help="also log plugin stderr output and requests")
    return parser.parse_args()


def main() -> None:
    """Start the HTTP server."""
    args = parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    plugin_dir = args.plugin_dir.resolve()
    plugin_dir.mkdir(exist_ok=True)

    server = ThreadingHTTPServer((args.host, args.port), make_handler(plugin_dir, args.timeout))
    print(f"Alloy Plugin Connector running at http://{args.host}:{args.port}/metrics")
    server.serve_forever()


if __name__ == "__main__":
    main()
