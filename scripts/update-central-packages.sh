#!/usr/bin/env bash
# Resolve central NuGet versions for the repo target framework; optionally apply.
set -euo pipefail

cd "$(dirname "$0")/.."
exec python3 scripts/update-central-packages.py "$@"