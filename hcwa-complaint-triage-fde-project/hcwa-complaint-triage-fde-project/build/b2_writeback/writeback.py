"""B2 - Safe write-back to FieldFlow and a nightly reconciliation.

Run the tests:  pytest build/b2_writeback -q
"""
import time


class WriteFailed(Exception):
    pass


def safe_create(api, payload, max_attempts=4, base_delay=0.5, sleep=time.sleep):
    """Create a work order for payload['complaint_id'] WITHOUT ever creating a duplicate.

    FieldFlow has no idempotency key, so before EVERY attempt call api.find(complaint_id).
    - If an order already exists, return its work_order_id (do not create another).
    - Otherwise call api.create(payload) and return the id.
    - On TimeoutError wait base_delay * 2**(attempt-1) seconds using `sleep` (0.5, 1, 2 ...), then try again.
      Do not sleep after the last attempt. After max_attempts raise WriteFailed.
    - A payload without 'complaint_id' is bad data: raise ValueError at once, do not call the API.
    """
    raise NotImplementedError


URGENCY_RANK = {"P1": 1, "P2": 2, "P3": 3}


def reconcile(approved, work_orders):
    """Compare yesterday's approved triage rows with the work orders in FieldFlow.

    approved:    dicts with triage_ref, complaint_id, category, urgency
    work_orders: dicts with work_order_id, complaint_id, category, urgency, created_by, status
    Match on complaint_id. Return a dict of SORTED lists:
      missing     - complaint_ids with no work order
      duplicates  - complaint_ids with 2+ work orders
      changed     - complaint_ids whose work order has a different category
      downgraded  - complaint_ids whose work order urgency is lower priority than approved (P1 -> P2 ...)
      cancelled   - complaint_ids whose work order status is 'Cancelled'
      unexpected  - work_order_ids whose complaint_id is not in approved
    """
    raise NotImplementedError


if __name__ == "__main__":
    import csv, json
    rd = lambda p: list(csv.DictReader(open(p, newline="", encoding="utf-8")))
    print(json.dumps(reconcile(rd("data/triage_approved_day.csv"), rd("data/fieldflow_orders_day.csv")), indent=2))
