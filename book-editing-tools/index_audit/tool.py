"""Expose the automatic Word TOC coverage audit to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Return index coverage and unresolved entries in the shared response envelope.

    Use `index_audit` as the request operation and supply the DOCX
    source and optional article level in `params`.
    """
    return run_request("index_audit", payload)


if __name__ == "__main__":
    cli("index_audit")
