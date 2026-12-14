"""Expose Word article text extraction to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Extract one TOC-selected article in the shared response envelope."""
    return run_request("manuscript_extract_article", payload)


if __name__ == "__main__":
    cli("manuscript_extract_article")
