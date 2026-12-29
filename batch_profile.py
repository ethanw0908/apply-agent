"""Local-only overrides for the application runner."""
import os
import re
import unicodedata
from pathlib import Path


def normal(text):
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]", "", plain.lower())


def resume_path(person, fallback, desktop):
    override = os.getenv("APPLY_RESUME")
    if override:
        return Path(override).expanduser().resolve(strict=True)
    if desktop.is_dir():
        target = normal(person["first_name"] + person["last_name"] + " Finance Resume")
        hits = [p for p in desktop.iterdir() if p.suffix.lower() == ".pdf"
                and p.is_file() and not p.is_symlink() and normal(p.stem) == target]
        if len(hits) > 1:
            raise SystemExit("Multiple matching desktop PDFs. Set APPLY_RESUME to one path.")
        if hits:
            return hits[0]
    return fallback


def levels(records, overrides):
    result = [dict(row) for row in records]
    for pair in filter(None, overrides.split(",")):
        language, _, level = pair.strip().partition("=")
        if not language.isalpha() or level not in ("Beginner", "Intermediate", "Advanced", "Fluent"):
            raise SystemExit("Use APPLY_LANGUAGES in the format Language=Level,Language=Level")
        matches = [r for r in result if normal(r["language"]) == normal(language)]
        if len(matches) > 1:
            raise SystemExit("Duplicate language in private profile")
        if not matches:
            result.append({"language": language})
        row = matches[0] if matches else result[-1]
        row.update(dict.fromkeys(("speaking", "reading", "listening", "writing", "overall"), level))
    return result
