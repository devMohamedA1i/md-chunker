# rag-md-chunker

Structure-aware Markdown splitter preserving heading breadcrumbs, code blocks, and tables.
Written in Python for RAG pipelines and local search, it runs locally and its test suite is fully testable offline.

## Problem

Naive splitters orphan code and lose section context. This chunker keeps fences intact, tracks heading breadcrumbs, and prefixes continuation chunks with their path.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Chunk a document:

```bash
rag-md-chunker guide.md --max-chars 2000 --json > chunks.json
```

3. Python API:

```python
from rag_md_chunker import chunk_markdown

chunks = chunk_markdown("# Title\n\nBody")
print(chunks[0].breadcrumb)
```

## Architecture

Blocks split at headings and fence boundaries. The breadcrumb stack follows heading levels; long blocks split on sentence boundaries (then spaces) while fences stay whole.

## Usage

CLI flags: positional `input`, `--max-chars`, `--overlap-chars`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
