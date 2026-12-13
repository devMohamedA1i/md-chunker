"""CLI for rag-md-chunker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import chunk_markdown


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-md-chunker", description="Chunk Markdown preserving heading breadcrumbs."
    )
    p.add_argument("input", nargs="?", default="-")
    p.add_argument("--max-chars", type=int, default=2000)
    p.add_argument("--overlap-chars", type=int, default=200)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
    chunks = chunk_markdown(text, args.max_chars, args.overlap_chars)
    if args.json:
        print(json.dumps([c.to_dict() for c in chunks], indent=2))
    else:
        for chunk in chunks:
            print(f"--- {chunk.start_line}-{chunk.end_line} {' > '.join(chunk.breadcrumb)}")
            print(chunk.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
