"""B4 - Mask personal data before text leaves HCWA, and profile a billing extract (standard library only).

Run the tests:  pytest build/b4_masking -q
"""
import hashlib
import re
from datetime import datetime


def pseudonym(value, salt):
    """Stable pseudonym: 'P' + the first 8 hex characters of sha256(salt + value). Same input, same output."""
    raise NotImplementedError


def parse_date(text):
    """Accept 'YYYY-MM-DD' or 'DD/MM/YYYY'. Return an ISO 'YYYY-MM-DD' string, or None if empty or invalid."""
    raise NotImplementedError


def mask_row(row, salt):
    """Return a copy of a billing row for use outside HCWA:
      customer_id -> pseudonym(customer_id, salt)
      customer_name -> '[NAME]'; phone -> '[PHONE]'; service_address -> '[ADDRESS]'; meter_id -> '[METER]'
      (an EMPTY phone, address or meter stays empty)
      last_read_date and connection_date -> parse_date(...)
      every other column unchanged."""
    raise NotImplementedError


def mask_text(text, row):
    """Replace, inside free text: the row's customer_name with [NAME], phone with [PHONE], service_address
    with [ADDRESS], meter_id with [METER] (skip empty values), then ANY run of 5 or more digits with [NUMBER]."""
    raise NotImplementedError


def missing_rates(rows, columns):
    """Return {column: share of rows where the value is empty or whitespace} (0 to 1)."""
    raise NotImplementedError


if __name__ == "__main__":
    import csv
    rows = list(csv.DictReader(open("data/billing_extract_sample.csv", newline="", encoding="utf-8")))
    print(missing_rates(rows, ["phone", "service_address", "meter_id"]))
    print(mask_row(rows[0], "demo-salt"))
