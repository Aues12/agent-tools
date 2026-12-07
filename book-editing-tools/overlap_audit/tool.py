"""Expose cross-manuscript title matching to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Return cross-source title matches in the shared response envelope.

    Use `overlap_audit` as the request operation and supply at least two
    manuscript paths in `params`.
    """
    return run_request("overlap_audit", payload)


if __name__ == "__main__":
    cli("overlap_audit")
