#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

# Cloud setup can write to the checkout even when the home directory is read-only.
export UV_CACHE_DIR="${UV_CACHE_DIR:-$PWD/.cache/uv}"
export npm_config_cache="${npm_config_cache:-${NPM_CONFIG_CACHE:-$PWD/.cache/npm}}"

echo "Checking development environment..."
for tool in python3 uv node npm; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        printf 'Required command is missing: %s\n' "$tool" >&2
        exit 1
    fi
done

python3 --version
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    echo "Python 3.11 or newer is required." >&2
    exit 1
fi

node --version
if [[ $(node -p 'process.versions.node.split(".")[0]') != 24 ]]; then
    echo "Node.js 24 is required to match the graph viewer CI job." >&2
    exit 1
fi

echo "Installing locked Python development dependencies..."
uv sync --locked --extra book-editing --python "$(command -v python3)"
uv run --no-sync uv pip check

echo "Installing locked graph viewer dependencies..."
npm ci --prefix visual-tools/semantic_graph_viewer

echo "Development environment ready."
