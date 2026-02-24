#!/bin/bash
# Journaler scheduled execution script
# Runs nightly to consolidate memory and clean workspace.

set -euo pipefail

# Locate workspace relative to this script unless explicitly overridden.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_WORKSPACE="$(cd "$SCRIPT_DIR/../../.." && pwd)"
WORKSPACE="${OPENCLAW_WORKSPACE:-$DEFAULT_WORKSPACE}"
LOG_FILE="/var/log/journaler.log"

export PATH="/usr/local/bin:/usr/bin:/bin"
export OPENCLAW_WORKSPACE="$WORKSPACE"
export PYTHONPATH="$WORKSPACE"

mkdir -p "$(dirname "$LOG_FILE")"

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S %Z')] $1" >> "$LOG_FILE"
}

log "=== Journaler started (workspace=$WORKSPACE) ==="

if [ ! -f "$SCRIPT_DIR/cleanup_workspace.py" ]; then
  log "ERROR: cleanup script not found at $SCRIPT_DIR/cleanup_workspace.py"
  exit 1
fi

cd "$SCRIPT_DIR"
python3 cleanup_workspace.py

log "=== Journaler completed ==="
