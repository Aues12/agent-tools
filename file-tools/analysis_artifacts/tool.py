"""Manage project-local JSON analysis results and resolve typed file references."""

import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

VERSION = "0.1.0"
MANIFEST = ".analysis/manifest.json"


# --- Validation ---
# Treat the project root as trusted and check each path supplied beneath it.


def _root(project_root):
    """Resolve an existing project directory."""
    if not isinstance(project_root, (str, Path)) or not str(project_root).strip():
        raise ValueError("Expected project_root")
    root = Path(project_root).resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    return root


def _relative(value):
    """Validate a relative path using forward slashes."""
    if (
        not isinstance(value, str)
        or not value
        or any(c in value for c in ("\\", ":", "\0"))
        or any(part in ("", ".", "..") for part in value.split("/"))
    ):
        raise ValueError("Expected a project-relative POSIX path")
    return value


def _file(root, relative):
    """Reject symlink traversal and special files, including broken links."""
    path = root
    for part in _relative(relative).split("/"):
        path = path / part
        if path.is_symlink():
            raise ValueError(f"Symlink not allowed: {relative}")
    if path.exists() and not path.is_file():
        raise ValueError(f"Expected a regular file: {relative}")
    return path


def _kind(value):
    """Validate the artifact type used in paths and IDs."""
    if not isinstance(value, str) or not re.fullmatch("[a-z][a-z0-9_]*", value):
        raise ValueError("Invalid artifact type")
    return value


# --- Identity & Addressing ---
# Each type and source pair has one storage slot. Changing analysis parameters
# reuses the same ID and path, so replacement requires explicit overwrite.


def _artifact_slot(kind, source):
    """Choose a stable artifact ID and storage path."""
    _kind(kind)
    if source is not None:
        _relative(source)
        if source == "project" or source.split("/")[0] == ".analysis":
            raise ValueError("Reserved source path")
        folder = "cache/semantic_ast" if kind == "module" else "modules"
        return f"{kind}:{source}", f".analysis/{folder}/{source}/{kind}.json"
    folder = (
        "indexes"
        if kind.endswith("_index")
        else "graphs"
        if kind.endswith("_graph")
        else "project"
    )
    return f"{kind}:project", f".analysis/{folder}/{kind}.json"


# --- Serialization & Integrity ---
# Hash the exact bytes written to disk so readers can detect later changes.


def _digest(data):
    """Return the SHA-256 hash of bytes as hexadecimal text."""
    return hashlib.sha256(data).hexdigest()


def _encode(value):
    """Encode JSON consistently so its hash is reproducible."""
    return (
        json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2)
        + "\n"
    ).encode()


# --- Storage ---
# The manifest holds metadata. Each producer result lives in its own JSON file.


def _manifest(root):
    """Load and validate the artifact index, or start an empty one."""
    path = _file(root, MANIFEST)
    if not path.exists():
        return {"schema_version": VERSION, "artifacts": {}}
    doc = json.loads(path.read_bytes())
    if (
        not isinstance(doc, dict)
        or doc.get("schema_version") != VERSION
        or not isinstance(doc.get("artifacts"), dict)
    ):
        raise ValueError("Unsupported or invalid manifest")
    for key, entry in doc["artifacts"].items():
        if not isinstance(entry, dict):
            raise ValueError("Invalid manifest entry")
        if not {"source", "producer", "source_hash"} <= entry.keys():
            raise ValueError("Incomplete manifest entry")
        if entry["producer"] is not None and not isinstance(entry["producer"], str):
            raise ValueError("Invalid manifest producer")
        source = entry["source"]
        # Recompute the expected ID and path rather than trusting the manifest.
        identity, target = _artifact_slot(entry.get("type"), source)
        if (
            key != identity
            or entry.get("path") != target
            or entry.get("scope") != ("module" if source else "project")
            or not isinstance(entry.get("parameters"), dict)
        ):
            raise ValueError(f"Invalid manifest entry: {key}")
        for field in ("artifact_hash", "source_hash"):
            if field == "source_hash" and source is None:
                if entry[field] is not None:
                    raise ValueError("Unexpected project source hash")
                continue
            if not isinstance(entry.get(field), str) or not re.fullmatch(
                "[a-f0-9]{64}", entry[field]
            ):
                raise ValueError(f"Invalid {field}")
    return doc


def _replace(path, data):
    """Stage in the target directory for atomic publication."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        staged = Path(temp.name)
    try:
        staged.write_bytes(data)
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)


def _entry(root, artifact_id):
    """Look up an artifact by its exact manifest ID."""
    if not isinstance(artifact_id, str) or not artifact_id:
        raise ValueError("Expected artifact_id")
    return _manifest(root)["artifacts"].get(artifact_id)


def _read(root, entry):
    """Read an artifact after verifying its hash and type."""
    data = _file(root, entry["path"]).read_bytes()
    if _digest(data) != entry["artifact_hash"]:
        raise ValueError("Artifact hash mismatch")
    value = json.loads(data)
    if not isinstance(value, dict) or value.get("type") != entry["type"]:
        raise ValueError("Artifact type mismatch")
    return value


# --- Public Operations ---
# Only save_artifact writes files. Start with load_artifact to follow a read.


def save_artifact(
    project_root,
    artifact,
    source=None,
    producer=None,
    parameters=None,
    overwrite=False,
    source_hash=None,
):
    """Save a typed result, refusing accidental replacement and stale input."""
    root = _root(project_root)
    if not isinstance(artifact, dict) or "$ref" in artifact:
        raise ValueError("Supply an inline artifact object")
    kind = _kind(artifact.get("type"))
    key, relative = _artifact_slot(kind, source)
    if not isinstance(overwrite, bool) or (
        parameters is not None and not isinstance(parameters, dict)
    ):
        raise ValueError("Expected boolean overwrite and object parameters")
    if producer is not None and (not isinstance(producer, str) or not producer.strip()):
        raise ValueError("Invalid producer")
    data = _encode(artifact)
    target = _file(root, relative)
    manifest_path = _file(root, MANIFEST)
    # Record the source hash so later checks can detect stale results.
    actual = _digest(_file(root, source).read_bytes()) if source else None
    if source_hash is not None and source_hash != actual:
        raise ValueError("Source hash mismatch")
    entry = {
        "type": kind,
        "path": relative,
        "scope": "module" if source else "project",
        "source": source,
        "source_hash": actual,
        "artifact_hash": _digest(data),
        "producer": producer,
        "parameters": parameters or {},
    }
    _encode(entry)  # Validate JSON metadata before creating directories.
    # Creating the lock directory prevents simultaneous writers.
    lock = manifest_path.parent / ".write-lock"
    lock.parent.mkdir(exist_ok=True)
    lock.mkdir()
    try:
        manifest = _manifest(root)
        entries = manifest["artifacts"]
        existed = key in entries
        # Never replace a registered artifact without permission or an untracked file.
        if (existed and not overwrite) or (target.exists() and not existed):
            raise FileExistsError(f"Occupied artifact slot: {key}")
        previous = target.read_bytes() if target.exists() else None
        entries[key] = entry
        encoded = _encode(manifest)
        _replace(target, data)
        try:
            _replace(manifest_path, encoded)
        except OSError:
            # Restore the previous artifact if publishing the manifest fails.
            if previous is None:
                target.unlink()
            else:
                _replace(target, previous)
            raise
    finally:
        lock.rmdir()
    return {
        "artifact_id": key,
        "path": relative,
        "status": "updated" if existed else "created",
    }


def load_artifact(project_root, artifact_id):
    """Load a verified producer result by exact manifest ID."""
    root = _root(project_root)
    entry = _entry(root, artifact_id)
    if entry is None:
        raise LookupError(f"Unknown artifact: {artifact_id}")
    return _read(root, entry)


def list_artifacts(project_root, type=None, source=None, scope=None):
    """Filter manifest metadata without opening the artifacts."""
    if type is not None:
        _kind(type)
    if source is not None:
        _relative(source)
    if scope not in (None, "module", "project"):
        raise ValueError("Unknown scope")
    entries = _manifest(_root(project_root))["artifacts"]
    return [
        {"artifact_id": key, **entry}
        for key, entry in sorted(entries.items())
        if (type is None or entry["type"] == type)
        and (source is None or entry["source"] == source)
        and (scope is None or entry["scope"] == scope)
    ]


def check_artifact(project_root, artifact_id):
    """Check artifact bytes and source bytes independently."""
    root = _root(project_root)
    entry = _entry(root, artifact_id)
    result = {
        "exists": False,
        "integrity": "missing",
        "freshness": "unknown",
        "reasons": [],
    }
    if entry is None:
        result["reasons"].append("not_registered")
        return result
    path = _file(root, entry["path"])
    if path.exists():
        result["exists"] = True
        if _digest(path.read_bytes()) == entry["artifact_hash"]:
            result["integrity"] = "valid"
        else:
            result["integrity"] = "invalid"
            result["reasons"].append("artifact_changed")
    else:
        result["reasons"].append("artifact_missing")
    # Integrity describes the artifact; freshness describes its source.
    if entry["source"]:
        source = _file(root, entry["source"])
        if source.exists() and _digest(source.read_bytes()) == entry["source_hash"]:
            result["freshness"] = "fresh"
        else:
            result["freshness"] = "stale"
            result["reasons"].append(
                "source_changed" if source.exists() else "source_missing"
            )
    return result


# --- Shared Access ---
# Python callers can supply inline data or a registered path to the same consumer.


def resolve_artifact(value, *, project_root, expected_type):
    """Resolve a top-level file reference or accept a typed inline object."""
    _kind(expected_type)
    if not isinstance(value, dict):
        raise ValueError("Expected an artifact object")
    if "$ref" in value:
        if set(value) != {"$ref"}:
            raise ValueError("Reference must contain only $ref")
        relative = _relative(value["$ref"])
        root = _root(project_root)
        # References may only point to registered artifacts of the expected type.
        entries = _manifest(root)["artifacts"].values()
        entry = next((item for item in entries if item["path"] == relative), None)
        if entry is None or entry["type"] != expected_type:
            raise ValueError("Unknown reference or unexpected artifact type")
        value = _read(root, entry)
    if value.get("type") != expected_type:
        raise ValueError("Unexpected artifact type")
    return value


# Map request names to the functions available through the JSON interface.
# --- Communication ---
# Expose the four storage operations through the JSON request envelope.


OPERATIONS = {
    "save_artifact": save_artifact,
    "load_artifact": load_artifact,
    "list_artifacts": list_artifacts,
    "check_artifact": check_artifact,
}


def run(input_data):
    """Dispatch one JSON request."""
    try:
        if not isinstance(input_data, dict) or not isinstance(
            input_data.get("params"), dict
        ):
            raise ValueError("Expected operation and params")
        op = input_data.get("operation")
        if op not in OPERATIONS:
            raise ValueError("Unknown operation")
        result = OPERATIONS[op](**input_data["params"])
        return {
            "success": True,
            "message": f"{op} completed",
            "result": result,
            "meta": {"operation": op},
        }
    except (OSError, ValueError, TypeError, LookupError) as exc:
        return _error(exc)


def _error(exc):
    """Convert an exception into the standard error response."""
    return {
        "success": False,
        "message": str(exc),
        "error": {"type": type(exc).__name__, "message": str(exc)},
    }


if __name__ == "__main__":
    # Read one JSON request from stdin and write one JSON response to stdout.
    try:
        response = run(json.load(sys.stdin))
    except ValueError as exc:
        response = _error(exc)
    print(json.dumps(response, ensure_ascii=False))
    sys.exit(0 if response["success"] else 1)
