"""Accept a raw API key or a pasted .env assignment, without evaluating it."""
import os


def api_key():
    raw = os.getenv('VIBI_API_KEY', '').strip().lstrip('\ufeff')
    for line in raw.splitlines():
        name, sep, value = line.partition('=')
        if sep and name.strip() == 'VIBI_API_KEY':
            raw = value.strip()
            break
    key = raw.strip('"\'').strip()
    if not key or not key.isascii() or not key.isprintable() or ' ' in key:
        raise SystemExit('::error::VIBI_API_KEY is missing or malformed')
    return key
