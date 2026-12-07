"""Expose article inventory and pagination to Python and stdin JSON callers."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import cli, run_request


def run(payload: dict) -> dict:
    """Return an inventory page in the shared response envelope.

    Use `manuscript_inventory` as the request operation and supply the source
    and any discovery or pagination options in `params`.
    """
    return run_request("manuscript_inventory", payload)


if __name__ == "__main__":
    cli("manuscript_inventory")
