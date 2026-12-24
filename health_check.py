import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone

def check_endpoint(url: str, timeout: int = 5) -> int:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    start = time.perf_counter()

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CloudHealthCheck/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            elapsed_ms = (time.perf_counter() - start) * 1000
            status = response.status
            if 200 <= status < 400:
                print(f"[{timestamp}] HEALTHY | {url} | HTTP {status} | {elapsed_ms:.1f} ms")
                return 0
            print(f"[{timestamp}] DEGRADED | {url} | HTTP {status} | {elapsed_ms:.1f} ms")
            return 1
    except urllib.error.HTTPError as e:
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"[{timestamp}] UNHEALTHY | {url} | HTTP {e.code} ({e.reason}) | {elapsed_ms:.1f} ms")
        return 1
    except urllib.error.URLError as e:
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"[{timestamp}] UNREACHABLE | {url} | Error: {e.reason} | {elapsed_ms:.1f} ms")
        return 1

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 health_check.py <url>")
        sys.exit(2)
    sys.exit(check_endpoint(sys.argv[1]))
