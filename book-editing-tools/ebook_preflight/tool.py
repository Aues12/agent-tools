"""Expose DOCX checks for ebook preparation to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Return DOCX review flags and counts in the shared response envelope.

    Use `ebook_preflight` as the request operation and supply the DOCX path
    and any blank-run threshold in `params`.
    """
    return run_request("ebook_preflight", payload)


if __name__ == "__main__":
    cli("ebook_preflight")
