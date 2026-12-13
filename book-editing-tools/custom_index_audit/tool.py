"""Expose the DOCX index coverage audit to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Return index coverage and unresolved entries in the shared response envelope.

    Use `custom_index_audit` as the request operation and supply the manuscript
    source and any index options in `params`.
    """
    return run_request("custom_index_audit", payload)


if __name__ == "__main__":
    cli("custom_index_audit")
