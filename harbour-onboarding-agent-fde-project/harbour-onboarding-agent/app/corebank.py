"""B4 - Reliable write-back to core banking."""
import hashlib
import time

import httpx


class CoreBankError(Exception):
    def __init__(self, message, status=None, idempotency_key=None):
        super().__init__(message)
        self.status, self.idempotency_key = status, idempotency_key


def idempotency_key(applicant_id):
    """Stable key for one applicant: 'acct-' + first 24 hex chars of sha256(applicant_id)."""
    # TODO B4: hash the applicant id
    raise NotImplementedError


def create_account(client, applicant_id, legal_name, registration_no, approved_by, max_retries=3, backoff=0.2, sleep=None):
    """POST /core/accounts with header Idempotency-Key and JSON {legal_name, registration_no, approved_by}.

    Success is HTTP 200 or 201; return the response JSON. Retry up to `max_retries` times (so at most max_retries + 1
    attempts), ALWAYS with the same key, when the call times out, hits a transport error, or returns a 5xx status.
    Wait backoff * 2**attempt seconds between attempts using `sleep` (default time.sleep, looked up at call time). Never retry a 4xx: raise CoreBankError with the
    status immediately. When retries are exhausted raise CoreBankError(status=..., idempotency_key=key).
    """
    # TODO B4: retry loop with one stable idempotency key
    raise NotImplementedError
