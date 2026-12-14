"""Claude Code Stop hook: ask the claim-checking service whether this reply may go out."""

import json
import os
import sys
import urllib.request


def main() -> int:
    base = os.environ.get("HEARSAY_URL", "").strip().rstrip("/")
    if not base:
        return 0
    body = {**json.load(sys.stdin), "provider_override": "http_api"}
    request = urllib.request.Request(
        f"{base}/hooks/claude-stop",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        sys.stdout.write(response.read().decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
