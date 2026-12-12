#!/usr/bin/env bash
set -euo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
repo="$(git -C "$dir" rev-parse --show-toplevel)"
git -C "$repo" pull --ff-only
exec "$dir/install.sh" "$@"
