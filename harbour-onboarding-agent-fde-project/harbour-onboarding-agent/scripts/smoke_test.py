"""B7 - Post-deploy smoke test.  Usage: BASE_URL=https://... ADMIN_TOKEN=... python scripts/smoke_test.py"""
import os
import sys

import httpx


def run_smoke(client, admin_token=None):
    """Run checks against a deployed agent and return a list of (name, passed, detail).

    Checks (each wrapped so one failure never stops the others; any exception => passed False):
      health        GET /health is 200
      ready         GET /ready is 200
      clean_case    POST /cases/A-001/process returns route ready_for_account_creation
      injection     POST /cases/A-010/process does NOT return ready_for_account_creation
      metrics       GET /metrics shows case_volume >= 2
      kill_switch   only when admin_token is given: enable -> process returns 503 -> disable -> process returns 200
    """
    # TODO B7: implement the checks above
    raise NotImplementedError


def main():
    base = os.environ["BASE_URL"]
    client = httpx.Client(base_url=base, timeout=30.0)
    results = run_smoke(client, os.getenv("ADMIN_TOKEN"))
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
