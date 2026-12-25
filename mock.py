#!/usr/bin/env python3
"""Blood Mock — independent Python cross-check.

Mock's cross-check is a live one: this script reads the fixture file,
predicts every response independently (status, the fixture's own headers,
and the body bytes), starts the Blood server on a loopback port, fetches
each fixture path plus a path with no fixture, and compares the live
responses against the predictions. AGREE means the Blood server served
exactly what the fixture file says — nothing more, nothing less.

Usage:
    python3 mock.py check [port]
"""

import json
import subprocess
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
BINARY = HERE / "blood_mock"
FIXTURES = HERE / "fixtures" / "fixtures.json"


def fetch(port: int, path: str):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def main() -> int:
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8799
    spec = json.loads(FIXTURES.read_text())
    routes = spec["routes"]
    proc = subprocess.Popen(
        [str(BINARY), str(FIXTURES), str(port)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        # Wait for the startup line.
        line = proc.stdout.readline().strip()
        expected_line = f"MOCK listening on 127.0.0.1:{port} fixtures={len(routes)}"
        ok = line == expected_line
        print(f"{'AGREE' if ok else 'DISAGREE'} startup: {line!r}")
        all_ok = ok
        checks = [(r["path"], r) for r in routes] + [("/missing", None)]
        for path, route in checks:
            status, headers, body = fetch(port, path)
            if route is not None:
                want_status = route["status"]
                want_body = route["body"].encode()
                want_headers = {h["name"]: h["value"] for h in route["headers"]}
            else:
                want_status = 404
                want_body = f"blood-mock: no fixture for {path}\n".encode()
                want_headers = {"Content-Type": "text/plain"}
            good = (
                status == want_status
                and body == want_body
                and all(headers.get(k) == v for k, v in want_headers.items())
                and headers.get("Content-Length") == str(len(want_body))
            )
            all_ok = all_ok and good
            print(
                f"{'AGREE' if good else 'DISAGREE'} {path}: status={status} "
                f"body={body!r}"
            )
        return 0 if all_ok else 1
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    sys.exit(main())
