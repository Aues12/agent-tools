"""Expose the manuscript date-order audit to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Return date inversions and undated articles in the shared response envelope.

    Use `chronology_audit` as the request operation and supply the manuscript
    and audit options in `params`.
    """
    return run_request("chronology_audit", payload)


if __name__ == "__main__":
    cli("chronology_audit")
