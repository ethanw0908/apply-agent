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
if [[ ! -s "$home/documents/resume.pdf" || ! -s "$home/profiles/application.local.json" ]]; then
  echo "Missing résumé or profile. Run bash install.sh first." >&2
  exit 1
fi
exec "$home/.venv/bin/python" -u agent.py \
  --linkedin "${mode[@]}" --us-work-authorized --retry-review \
  --keywords "Investment Banking Summer Analyst" \
  --location "New York, New York, United States" \
  --start-page 1 --pages 10 --limit 0
