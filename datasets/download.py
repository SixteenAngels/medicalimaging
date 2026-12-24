"""Download an explicitly authorized public HTTPS artifact with pinned SHA-256."""
import argparse
import hashlib
import os
import re
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

def download(url, output, expected, max_bytes):
    if urlparse(url).scheme != "https" or not re.fullmatch(r"[a-fA-F0-9]{64}", expected):
        raise ValueError("HTTPS and SHA-256 required")
    if output.exists() or max_bytes <= 0:
        raise ValueError("Output must be new and size limit positive")
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=output.parent)
    try:
        digest, size = hashlib.sha256(), 0
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(url, timeout=60) as response:
            if urlparse(response.geturl()).scheme != "https":
                raise ValueError("Insecure redirect")
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > max_bytes:
                    raise ValueError("Size limit exceeded")
                digest.update(chunk)
                f.write(chunk)
        if digest.hexdigest() != expected.lower():
            raise ValueError("Checksum mismatch")
        os.link(temp, output)
    finally:
        os.unlink(temp)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("url")
    p.add_argument("output", type=Path)
    p.add_argument("--sha256", required=True)
    p.add_argument("--max-bytes", type=int, required=True)
    p.add_argument("--authorized", action="store_true", required=True)
    a = p.parse_args()
    download(a.url, a.output, a.sha256, a.max_bytes)
