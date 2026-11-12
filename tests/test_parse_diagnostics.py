import contextlib,io,json,tempfile,unittest
from pathlib import Path
from backend.parser import PythonParser,UniversalParser
class ParseDiagnostics(unittest.TestCase):
    def test_optional_collector_keeps_output_machine_readable(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'good.py').write_text('def target():return 1');(root/'bad.py').write_text('def broken(')
            for parser in [PythonParser,UniversalParser]:
                errors=[];out=io.StringIO()
                with contextlib.redirect_stdout(out):modules,symbols=parser.parse_repo(str(root),diagnostics=errors)
                self.assertEqual(out.getvalue(),'');self.assertEqual(set(modules),{'good'});self.assertIn('good.target',symbols);self.assertEqual(len(errors),1);self.assertEqual(errors[0]['kind'],'SyntaxError');json.dumps(errors)


    def test_syntax_errors_have_machine_readable_source_positions(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "broken.py").write_text("pass\nanswer =\n", encoding="utf-8")
            for parser in (PythonParser, UniversalParser):
                with self.subTest(parser=parser.__name__):
                    diagnostics = []
                    modules, symbols = parser.parse_repo(str(root), diagnostics=diagnostics)
                    self.assertEqual((modules, symbols), ({}, {}))
                    self.assertEqual(len(diagnostics), 1)
                    diagnostic = diagnostics[0]
                    self.assertEqual(diagnostic["line"], 2)
                    self.assertEqual(diagnostic["column"], 9)
                    self.assertEqual(diagnostic["end_line"], 2)
                    self.assertEqual(diagnostic["file"], str(root / "broken.py"))
