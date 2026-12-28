"""Keep all applicant records and the job ledger outside the public checkout."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
from unittest.mock import patch

HOME = Path(os.environ.get("APPLY_AGENT_HOME", "~/browser-agent")).expanduser().resolve()
PROFILE = HOME / "profiles" / "application.local.json"
V85 = "ba1ed841fab625cad8d32b51c40ef998336127c2d14b90991ef96eb1e217df40"


def load_profile(demo):
    path = Path(__file__).with_name("sample.json") if demo else PROFILE
    if not path.is_file():
        raise SystemExit("Run bash install.sh to import your private V85 profile.")
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("PERSON", "SCHOOL", "LANG", "WORK", "QUESTIONS", "job_scope"):
        if not data.get(key):
            raise ValueError(f"Missing profile section {key}")
    return data


def migrate():
    if PROFILE.exists():
        load_profile(False)
        print("Keeping existing local applicant profile.")
        return
    paths = [HOME / "recruit_v85.py", HOME / "v85-tests" / "recruit_v85.py"]
    source = next((p for p in paths if p.is_file() and
                   hashlib.sha256(p.read_bytes()).hexdigest() == V85), None)
    if not source:
        raise SystemExit("Original V85 script required for first import. Existing files left intact.")
    # --check selects a temporary database. An imported script does not run its CLI.
    with patch.object(sys, "argv", [str(source), "--check"]):
        legacy = runpy.run_path(str(source), run_name="legacy_profile")
    try:
        data = {k: legacy[k] for k in ("PERSON", "SCHOOL", "LANG", "WORK", "QUESTIONS")}
        import re
        scope = re.search(r"get\('jobSeqNo'\)==\['([^']+)'\]", source.read_text())
        if not scope:
            raise ValueError("Cannot recover scoped employer answers")
        data["job_scope"] = scope[1]
        PROFILE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=PROFILE.parent) as temp:
            json.dump(data, temp, indent=2)
            temp.flush()
            os.link(temp.name, PROFILE)
        print("Imported profile into", PROFILE)
    finally:
        legacy["db"].close()
        legacy["tmp"].cleanup()


if __name__ == "__main__":
    migrate()
