"""Expose manuscript edition comparison to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Return article differences between editions in the shared response envelope.

    Use `edition_diff` as the request operation and supply both source paths
    and any article heading levels in `params`.
    """
    return run_request("edition_diff", payload)


if __name__ == "__main__":
    cli("edition_diff")
