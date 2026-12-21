import csv, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import masking as mk

ROW = {"customer_id": "CU100200", "customer_name": "Ghada Mirza", "phone": "055-555-0615", "service_address": "68 Mill Street",
       "district": "District 3", "meter_id": "", "tariff_code": "R2", "last_read_date": "2026-10-28",
       "connection_date": "07/01/2007", "account_status": "Active", "property_type": "Residential"}

def test_pseudonym_is_stable_and_salted():
    a = mk.pseudonym("CU100200", "s1")
    assert a == mk.pseudonym("CU100200", "s1") and a != mk.pseudonym("CU100200", "s2") and a != mk.pseudonym("CU100201", "s1")
    assert re.fullmatch(r"P[0-9a-f]{8}", a)

def test_parse_date():
    assert mk.parse_date("2026-10-28") == "2026-10-28"
    assert mk.parse_date("07/01/2007") == "2007-01-07"
    assert mk.parse_date("31/02/2026") is None and mk.parse_date("") is None and mk.parse_date("soon") is None

def test_mask_row():
    m = mk.mask_row(ROW, "s1")
    assert m["customer_name"] == "[NAME]" and m["phone"] == "[PHONE]" and m["service_address"] == "[ADDRESS]"
    assert m["meter_id"] == ""                          # empty stays empty
    assert m["customer_id"] == mk.pseudonym("CU100200", "s1")
    assert m["connection_date"] == "2007-01-07" and m["last_read_date"] == "2026-10-28"
    assert m["district"] == "District 3" and m["tariff_code"] == "R2"
    assert ROW["customer_name"] == "Ghada Mirza"          # original untouched

def test_mask_text():
    t = "I am Ghada Mirza at 68 Mill Street, call 055-555-0615. Account 672937 is wrong."
    assert mk.mask_text(t, ROW) == "I am [NAME] at [ADDRESS], call [PHONE]. Account [NUMBER] is wrong."

def test_mask_text_skips_empty_fields():
    assert mk.mask_text("no water since morning", ROW) == "no water since morning"

def test_missing_rates():
    assert mk.missing_rates([ROW, dict(ROW, phone=" ")], ["phone", "meter_id"]) == {"phone": 0.5, "meter_id": 1.0}

def test_real_complaints_leave_no_long_numbers():
    d = os.path.join(os.path.dirname(__file__), "..", "..", "data")
    rows = list(csv.DictReader(open(os.path.join(d, "test_set_results.csv"), newline="", encoding="utf-8")))
    assert all(not re.search(r"\d{5,}", mk.mask_text(r["complaint_text"], {})) for r in rows)
