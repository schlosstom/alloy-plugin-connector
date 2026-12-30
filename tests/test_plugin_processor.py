"""Tests for plugin_processor and the shared utils. Run: python3 -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from plugin_processor import drop_duplicate_metadata, process_plugin_output  # noqa: E402
from utils import Sample, escape_label_value, format_metrics  # noqa: E402


class FormatMetricsTest(unittest.TestCase):
    def test_header_once_per_metric(self):
        samples = [
            Sample("m", "help", "gauge", 1, {"a": "x"}),
            Sample("m", "help", "gauge", 2, {"a": "y"}),
        ]
        out = format_metrics("p", samples).splitlines()
        self.assertEqual(sum(l.startswith("# TYPE m") for l in out), 1)
        self.assertIn('m{a="y"} 2', out)

    def test_label_escaping(self):
        self.assertEqual(escape_label_value('a"b\\c\nd'), 'a\\"b\\\\c\\nd')


class ProcessOutputTest(unittest.TestCase):
    def test_json_list(self):
        out = process_plugin_output('[{"name": "m", "value": 3, "labels": {"k": "v"}}]', "p")
        self.assertIn('m{k="v"} 3', out)
        self.assertIn("# TYPE m gauge", out)

    def test_json_invalid_items_are_skipped(self):
        out = process_plugin_output('[{"value": 1}, {"name": "ok", "value": 2}, {"name": "x", "value": "str"}]', "p")
        self.assertIn("ok 2", out)
        self.assertNotIn("None", out)
        self.assertNotIn("x ", out.replace("# HELP ok", ""))

    def test_scalar_json_is_not_a_metric(self):
        self.assertEqual(process_plugin_output("42", "p"), "")

    def test_raw_text_filters_invalid_lines(self):
        raw = "# HELP m h\n# TYPE m gauge\nm 1\ngarbage line here\nm2{a=\"b c\"} 2.5"
        out = process_plugin_output(raw, "p").splitlines()
        self.assertEqual(out, ["# HELP m h", "# TYPE m gauge", "m 1", 'm2{a="b c"} 2.5'])

    def test_raw_text_removes_duplicate_metadata(self):
        raw = "# TYPE m gauge\nm{a=\"1\"} 1\n# TYPE m gauge\nm{a=\"2\"} 2"
        out = process_plugin_output(raw, "p").splitlines()
        self.assertEqual(sum(l.startswith("# TYPE") for l in out), 1)

    def test_drop_duplicate_metadata(self):
        lines = ["# HELP m a", "m 1", "# HELP m a", "m 2"]
        self.assertEqual(drop_duplicate_metadata(lines), ["# HELP m a", "m 1", "m 2"])


if __name__ == "__main__":
    unittest.main()
