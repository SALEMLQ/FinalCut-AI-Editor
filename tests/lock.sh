#!/bin/bash
# Regenerates requirements.lock (hashes included) from requirements.in. Needs uv.
set -euo pipefail
cd "$(dirname "$0")/.."
MACOSX_DEPLOYMENT_TARGET=26.0 uv pip compile requirements.in --override overrides.txt --python-version 3.12 --python-platform aarch64-apple-darwin \
  --only-binary :all: --no-binary fcp-mcp --generate-hashes --custom-compile-command tests/lock.sh -q -o requirements.lock
