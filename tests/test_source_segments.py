import tempfile
import unittest
from pathlib import Path

from backend.parser import PythonParser


class SourceSegmentTests(unittest.TestCase):
    def test_keeps_unicode_separator_inside_literal(self):
        content = 'def first(): return "a\u2028b"\n\ndef second(): return "café"\n'
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.py"
            path.write_text(content, encoding="utf-8")
            _, symbols = PythonParser.parse_module(folder, str(path))
        self.assertEqual(symbols["sample.first"].source, 'def first(): return "a\u2028b"')
        self.assertEqual(symbols["sample.second"].source, 'def second(): return "café"')
