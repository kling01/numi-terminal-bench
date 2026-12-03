#!/usr/bin/env python3
"""Fetch the exact public research images in a pinned manifest; no credentials.

Running this command does not grant image reuse rights. Read docs/DATA_RIGHTS.md
and the original source terms before using these images for your intended use.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
import urllib.parse
import urllib.request

ALLOWED_HOSTS = {
    'www.chnmuseum.cn', 's3.amazonaws.com', 'images.metmuseum.org', 'ids.si.edu',
    'cngcoins.com', 'www.cngcoins.com', 'hcr.ashmus.ox.ac.uk', 'data1.geo.univie.ac.at',
}
MAX_BYTES = 12 * 1024 * 1024


def validate_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'https' or parsed.hostname not in ALLOWED_HOSTS or parsed.username or parsed.password:
        raise ValueError('image URL outside the declared HTTPS source allowlist')
    if parsed.port not in (None, 443):
        raise ValueError('unexpected source port')
    if parsed.hostname == 's3.amazonaws.com' and not parsed.path.startswith('/ccg-corporate-production/news-images/'):
        raise ValueError('unexpected source bucket')


class SourceRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_bytes(url):
    validate_url(url)
    request = urllib.request.Request(url, headers={'User-Agent': 'NumisBench-Research-SourceCheck/0.1'})
    with urllib.request.build_opener(SourceRedirectHandler).open(request, timeout=30) as response:
        if not response.headers.get('Content-Type', '').lower().startswith('image/'):
            raise ValueError('source did not return an image')
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('image exceeds download size limit')
    return data


def materialize(manifest_path, root, fetch=fetch_bytes):
    root = Path(root).resolve()
    rows = json.loads(Path(manifest_path).read_text(encoding='utf-8'))
    if not isinstance(rows, list) or not rows:
        raise ValueError('manifest must be a nonempty list')
    plan, destinations = [], set()
    for row in rows:
        raw_path = row.get('path', '')
        path = PurePosixPath(raw_path)
        if path.is_absolute() or '..' in path.parts or '\\' in raw_path or path.parts[:2] != ('.private', 'assets'):
            raise ValueError('unsafe image path')
        destination = (root / raw_path).resolve()
        if not destination.is_relative_to(root / '.private/assets'):
            raise ValueError('image path escapes cache')
        if destination in destinations:
            raise ValueError('duplicate image path')
        destinations.add(destination)
        validate_url(row.get('url', ''))
        digest = row.get('sha256', '')
        if not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest):
            raise ValueError('invalid pinned hash')
        plan.append((row, destination, digest))
    results = []
    for row, destination, digest in plan:
        if destination.exists():
            if not destination.is_file() or hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
                raise ValueError('existing cache differs from pinned bytes: ' + row['asset_id'])
            status = 'cached'
        else:
            payload = fetch(row['url'])
            if len(payload) > MAX_BYTES or hashlib.sha256(payload).hexdigest() != digest:
                raise ValueError('download hash mismatch: ' + row['asset_id'])
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as out:
                out.write(payload)
                temporary = Path(out.name)
            os.replace(temporary, destination)
            status = 'downloaded'
        results.append({'asset_id': row['asset_id'], 'status': status, 'sha256': digest})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=Path('data/image_manifest.json'))
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print(json.dumps(materialize(args.manifest, args.root), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, str(error) + '\n')


if __name__ == '__main__':
    main()
