# Slice IDE Platform

Python backend building blocks for dependency-aware code-context slicing. This repository currently contains parser, graph, slicing, soundness, and configuration modules. It does **not** yet include a runnable HTTP API, VS Code extension, or JetBrains plugin.

## Implemented

- Python AST symbol parsing and dependency-graph construction. Pass a `diagnostics` list to `PythonParser.parse_repo` to collect per-file errors without writing to stdout. Syntax errors include one-based `line` and `column` fields and end positions when the parser supplies them. Extracted symbol text preserves Unicode line separators inside string literals.
- Configurable callee/caller traversal depths, including zero-depth slices.
- Type/global references, source rendering, and static soundness diagnostics.
- `SliceResult.to_dict()` returns an independent, JSON-serializable report for future IDE clients.
- `symbols_in_order()` returns a copy, so consumers cannot mutate report ordering.

## Test

The core tests use the Python standard library:

```sh
python3 -m unittest discover -s tests -v
```

Run this command from the repository root. Optional service dependencies are listed in `backend/requirements.txt`; the core tests do not require a web server.

## Inspect a repository

```sh
python3 -m backend /path/to/python/repo
python3 -m backend /path/to/python/repo --target package.module.function
```

The first command lists dotted symbol IDs. The second emits a JSON dependency
slice. Both include per-file parse diagnostics in the JSON, and an unknown
target exits with status 1.

## Python integration

```python
import json
from backend.graph import RepoGraph
from backend.parser import PythonParser
from backend.slicer import slice_for

diagnostics = []
modules, symbols = PythonParser.parse_repo("/path/to/python/repo", diagnostics)
graph = RepoGraph(modules, symbols)
result = slice_for(graph, "package.module.function", callee_depth=2)
print(json.dumps(result.to_dict(), indent=2))
```

## Limits and next steps

Dynamic Python behavior can defeat static analysis. Inspect `sound`, `unsound_reasons`, and `unresolved` rather than treating a small slice as proof of complete coverage. Other-language parsers, a service endpoint, IDE extensions, and session integration remain future work.

## License

MIT. See [LICENSE](LICENSE).

## Developer resources

- [Feature usage and API contracts](docs/RECENT_IMPROVEMENTS.md)
- [Troubleshooting and recovery](docs/TROUBLESHOOTING.md)
- [Contributor checks and change review](docs/CONTRIBUTOR_CHECKLIST.md)

See [Python source extraction improvements](docs/NOVEMBER_IMPROVEMENTS.md).
