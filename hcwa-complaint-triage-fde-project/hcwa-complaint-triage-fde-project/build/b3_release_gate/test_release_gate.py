import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import release_gate as rg

def R(*items):
    return [{"measure": m, "old": o, "new": n} for m, o, n in items]

def test_clean_improvement_passes():
    res = rg.gate(R(("Overall accuracy", 85.0, 87.0), ("Water quality recall", 56.0, 60.0), ("Arabic accuracy", 75.0, 80.0)))
    assert res["passed"] and res["reasons"] == []
    assert res["improved"] == ["Overall accuracy", "Water quality recall", "Arabic accuracy"]

def test_overall_drop_within_limit_is_allowed():
    assert rg.gate(R(("Overall accuracy", 85.0, 83.5)))["passed"]
    assert rg.gate(R(("Overall accuracy", 85.0, 83.0)))["passed"]          # exactly 2.0

def test_overall_drop_beyond_limit_blocks():
    res = rg.gate(R(("Overall accuracy", 85.0, 82.9)))
    assert not res["passed"] and res["reasons"][0].startswith("overall")

def test_any_recall_fall_blocks_even_when_overall_rises():
    res = rg.gate(R(("Overall accuracy", 85.0, 90.0), ("Major leak recall", 90.0, 89.9)))
    assert not res["passed"] and res["reasons"][0].startswith("recall: Major leak recall")

def test_seconds_measure_is_never_an_improvement():
    res = rg.gate(R(("Overall accuracy", 85.0, 85.0), ("Median response time (seconds)", 3.4, 3.1)))
    assert res["improved"] == []

def test_latest_board_meeting():
    cal = [{"board_meeting_date": d, "submissions_close_date": s} for d, s in
           [("2027-03-10", "2027-03-05"), ("2027-03-24", "2027-03-19"), ("2027-04-14", "2027-04-09")]]
    assert rg.latest_board_meeting(cal, "2027-04-12") == ("2027-03-24", "2027-03-19")
    assert rg.latest_board_meeting(cal, "2027-04-07") == ("2027-03-24", "2027-03-19")   # cutoff exactly 24 March
    assert rg.latest_board_meeting(cal, "2027-03-01") is None

def test_earliest_pilot_is_a_monday():
    assert rg.earliest_pilot("2027-04-14") == "2027-05-03"
    assert rg.earliest_pilot("2027-03-24") == "2027-04-12"

def test_real_files_load():
    d = os.path.join(os.path.dirname(__file__), "..", "..", "data")
    assert len(rg.load_measures(os.path.join(d, "release_test_runs.csv"))) == 8
