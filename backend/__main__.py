"""Inspect the core Python slicer from a terminal."""

import argparse
import json
from pathlib import Path

from .graph import RepoGraph
from .parser import PythonParser
from .slicer import slice_for


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="root of the Python repository")
    parser.add_argument("--target", help="dotted symbol ID to slice; omit to list IDs")
    args = parser.parse_args(argv)
    if not args.repo.is_dir():
        parser.error(f"repository directory does not exist: {args.repo}")

    diagnostics = []
    modules, symbols = PythonParser.parse_repo(str(args.repo), diagnostics=diagnostics)
    if args.target is None:
        report = {"symbols": sorted(symbols)}
        status = 0
    elif args.target in symbols:
        graph = RepoGraph(modules, symbols)
        report = {"slice": slice_for(graph, args.target).to_dict()}
        status = 0
    else:
        report = {"error": f"Unknown symbol: {args.target}"}
        status = 1
    print(json.dumps({**report, "diagnostics": diagnostics}, indent=2))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
