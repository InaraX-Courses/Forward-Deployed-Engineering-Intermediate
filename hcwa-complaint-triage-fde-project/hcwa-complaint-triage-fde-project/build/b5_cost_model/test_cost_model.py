import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import cost_model as cm

INP = {"complaints_per_month_average": 1000, "tokens_in_per_complaint": 1000, "tokens_out_per_complaint": 200,
       "price_per_million_tokens_in": 2.0, "price_per_million_tokens_out": 10.0,
       "build_team_people": 2, "build_months": 3, "build_cost_per_person_month": 10000,
       "share_sent_to_a_person": 0.20, "minutes_per_reviewed_complaint": 3, "reviewer_cost_per_hour": 20,
       "hosting_option_A_monthly": 1000, "hcwa_staff_hours_workshops_and_labelling": 100, "hcwa_staff_cost_per_hour": 30,
       "staff_to_train": 10, "training_cost_per_person": 100, "support_fte": 0.5, "support_cost_per_fte_month": 8000}

def test_seven_parts_and_total():
    c = cm.first_year_cost(INP)
    # calls per month: 1000 * (1000*2 + 200*10) / 1e6 = 4.0; doubled, 12 months = 96
    assert round(c["model_calls"], 6) == 96
    assert c["build_team"] == 60000
    assert round(c["reviewers"], 6) == 2400          # 1000*0.2*3/60 = 10 h * 20 * 12
    assert c["hosting"] == 12000 and c["hcwa_staff"] == 3000 and c["change_work"] == 1000 and c["support"] == 48000
    assert round(c["total"], 6) == 96 + 60000 + 2400 + 12000 + 3000 + 1000 + 48000

def test_share_override_changes_only_reviewers():
    a, b = cm.first_year_cost(INP), cm.first_year_cost(INP, share_to_person=0.40)
    assert round(b["reviewers"], 6) == 4800
    assert round(b["total"] - a["total"], 6) == 2400

def test_volume_multiplier_scales_volume_driven_parts():
    a, b = cm.first_year_cost(INP), cm.first_year_cost(INP, volume_multiplier=2)
    assert round(b["model_calls"], 6) == 192 and round(b["reviewers"], 6) == 4800 and b["build_team"] == a["build_team"]

def test_later_year_excludes_one_off_costs_and_does_not_double_calls():
    assert round(cm.later_year_cost(INP), 6) == 48 + 2400 + 12000 + 48000

def test_real_inputs_load_and_run():
    inp = cm.load_inputs(os.path.join(os.path.dirname(__file__), "..", "..", "data", "cost_inputs.csv"))
    assert inp["build_team_people"] == 3 and "share_sent_to_a_person" in inp
    assert cm.first_year_cost(inp)["total"] > 100000
