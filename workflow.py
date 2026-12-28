"""Small, testable decisions about transitions between employer screens."""
import re
from urllib.parse import parse_qs, urlsplit


def job_ids(url):
    parts = urlsplit(url)
    keys = {'jobseqno', 'jobid', 'ghjid', 'requisitionid', 'reqid'}
    ids = {}
    for name, values in parse_qs(parts.query).items():
        key = name.lower().replace('_', '')
        if key in keys and len(values) == 1 and values[0].strip():
            ids[key] = values[0]
    if (parts.hostname or '').endswith('.myworkdayjobs.com'):
        match = re.search(r'_(R(?:EQ)?[-_]?\d+[A-Z0-9-]*)(?:/|$)', parts.path, re.I)
        if match:
            ids['workday'] = match[1].upper()
    return ids


def review_matches(verified, current, title, body):
    """Permit a title-free review only for a matching same-site requisition."""
    start, end = urlsplit(verified), urlsplit(current)
    if start.scheme != 'https' or end.scheme != 'https' or start.netloc != end.netloc:
        return False
    before, after = job_ids(verified), job_ids(current)
    shared = before.keys() & after.keys()
    if shared:
        return all(before[key] == after[key] for key in shared)
    label = ' '.join(re.findall(r'\w+', title.casefold()))
    text = ' '.join(re.findall(r'\w+', body.casefold()))
    return bool(label and f' {label} ' in f' {text} ')


def resume_step(text):
    """A generic Continue button by itself is insufficient evidence."""
    if re.search(r'failed|not uploaded|rejected|unable to upload|invalid file', text, re.I):
        return False
    resume = re.search(r'r[eé]sum[eé]|\bcv\b', text, re.I)
    confirmation = re.search(
        r'resume\.pdf\b|upload complete|successfully uploaded|(?:r[eé]sum[eé]|cv) (?:attached|uploaded|processed)',
        text, re.I,
    )
    return bool(resume and confirmation)


def listing_only(snapshot):
    """An Apply link next to search filters is an opener, not final delivery."""
    labels = {b['text'].lower() for b in snapshot['actions'] if b['final']}
    if not labels or not labels <= {'apply', 'apply now'}:
        return False
    return all(
        not field['required'] and
        (field['type'] == 'search' or field['key'] in {'location', 'keywords', 'search', 'job search'})
        for field in snapshot['fields']
    )
