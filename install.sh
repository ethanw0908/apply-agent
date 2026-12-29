#!/bin/bash
# Run the isolated tests before importing any personal information.
set -euo pipefail
umask 077
cd "$(dirname "$0")"
home="${APPLY_AGENT_HOME:-$HOME/browser-agent}"
py="$home/.venv/bin/python"
if [[ ! -x "$py" ]]; then
  echo "Expected the existing browser-agent Python environment at $py" >&2
  exit 1
fi
if (( $# > 1 )) || [[ $# == 1 && "$1" != --full-test ]]; then
  echo "Usage: bash install.sh [--full-test]" >&2
  exit 2
fi
stamp="$home/recruit-state/.setup-checked"
if [[ ! -f "$stamp" || "${1:-}" == --full-test ]]; then
  echo "Running offline checks..."
  "$py" -m compileall -q ./*.py
  "$py" check_static.py
  "$py" agent.py --check
  "$py" -m unittest -b test_answers test_portal test_recovery test_wait test_routes test_surname test_workflow
  if [[ "${1:-}" == --full-test ]]; then
    "$py" agent.py --test-browser
    "$py" -m unittest -v test_browser_portal
  fi
else
  echo "Setup already checked. Use bash install.sh --full-test to rerun all tests."
fi
"$py" local_profile.py
if [[ ! -s "$home/documents/resume.pdf" ]]; then
  echo "Missing $home/documents/resume.pdf" >&2
  exit 1
fi
mkdir -p "$home/recruit-state"
touch "$stamp"
echo "Ready. Run bash run.sh for drafts or bash run.sh --submit for live applications."
