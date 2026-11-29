import tempfile
import unittest
from pathlib import Path

from backend.graph import RepoGraph
from backend.parser import PythonParser
from backend.slicer import slice_for


class ModuleCallDependencyTests(unittest.TestCase):
    def build_graph(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            package = root / "pkg"
            package.mkdir()
            (package / "helpers.py").write_text("def work(): return 1\n")
            (package / "other.py").write_text("def work(): return 2\n")
            (package / "app.py").write_text(
                "import pkg.helpers\n"
                "import pkg.helpers as imported\n"
                "from . import helpers as relative\n"
                "def dotted(): return pkg.helpers.work()\n"
                "def aliased(): return imported.work()\n"
                "def local_relative(): return relative.work()\n"
                "def shadowed(relative): return relative.work()\n"
                "def missing(): return imported.unknown()\n"
                "def unloaded(): return pkg.other.work()\n"
            )
            return RepoGraph(*PythonParser.parse_repo(str(root)))

    def test_module_calls_add_dependencies_and_reverse_edges(self):
        graph = self.build_graph()
        callee = "pkg.helpers.work"
        callers = {"pkg.app.dotted", "pkg.app.aliased", "pkg.app.local_relative"}
        for caller in callers:
            with self.subTest(caller=caller):
                result = slice_for(graph, caller)
                self.assertEqual(result.callees, [callee])
                self.assertIn(callee, result.included)
                self.assertNotIn(caller, result.unresolved)
        self.assertEqual(graph.callers[callee], callers)

    def test_local_shadowing_and_unknown_attributes_stay_unresolved(self):
        graph = self.build_graph()
        for name, unresolved in (
            ("shadowed", "relative.work"),
            ("missing", "imported.unknown"),
            ("unloaded", "<expr>.work"),
        ):
            with self.subTest(name=name):
                symbol = graph.symbols[f"pkg.app.{name}"]
                self.assertEqual(symbol.calls, set())
                self.assertEqual(symbol.unresolved_calls, {unresolved})
