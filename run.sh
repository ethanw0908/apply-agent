#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
home="${APPLY_AGENT_HOME:-$HOME/browser-agent}"
mode=()
if [[ "${1:-}" == --submit ]]; then
  mode=(--submit --accounts --accept-terms)
  shift
fi
if [[ $# -ne 0 ]]; then
  echo "Usage: bash run.sh [--submit]" >&2
  exit 2
fi
if [[ ! -s "$home/profiles/application.local.json" ]]; then
  echo "Missing profile. Run bash install.sh first." >&2
  exit 1
fi
if [[ "${APPLY_US_AUTHORIZED:-}" == yes ]]; then mode+=(--us-work-authorized); fi
mkdir -p "$home/recruit-state"
exec 9>"$home/recruit-state/runner.lock"
flock -n 9 || { echo "Could not lock runner. Check for another active batch." >&2; exit 1; }
exec "$home/.venv/bin/python" -u agent.py \
  --linkedin "${mode[@]}" --retry-review \
  --keywords "${APPLY_KEYWORDS:-Investment Banking Summer Analyst}" \
  --location "${APPLY_LOCATION:-New York, New York, United States}" \
  --start-page "${APPLY_START:-1}" --pages "${APPLY_PAGES:-10}" --limit "${APPLY_LIMIT:-0}"
