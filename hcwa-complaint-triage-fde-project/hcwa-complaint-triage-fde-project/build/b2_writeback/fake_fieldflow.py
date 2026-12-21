"""A fake FieldFlow API with a flaky network. Provided - do not edit.

FieldFlow has NO idempotency key: calling create() twice makes two work orders.
fail_before: the first N create() calls raise TimeoutError and create nothing.
lose_reply_on: on these call numbers the work order IS created but TimeoutError is raised
               (the reply was lost) - this is what happened in tests T16 and T17.
"""


class FakeFieldFlow:
    def __init__(self, fail_before=0, lose_reply_on=()):
        self.fail_before = fail_before
        self.lose_reply_on = set(lose_reply_on)
        self.calls = 0
        self.orders = []

    def find(self, complaint_id):
        return [o for o in self.orders if o["complaint_id"] == complaint_id]

    def create(self, payload):
        self.calls += 1
        if self.calls <= self.fail_before:
            raise TimeoutError("no reply")
        order = dict(payload, work_order_id=f"WO-{9000 + len(self.orders) + 1}")
        self.orders.append(order)
        if self.calls in self.lose_reply_on:
            raise TimeoutError("reply lost")
        return order["work_order_id"]
