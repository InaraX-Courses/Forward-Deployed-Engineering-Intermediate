"""B5 - First-year cost model for the Option A (in-country cloud) service (standard library only).

data/cost_inputs.csv has: item, value, unit, source, how_sure.
Run the tests:  pytest build/b5_cost_model -q
"""
import csv


def load_inputs(path):
    """Return {item: float(value)} for every row whose value is a number. Skip other rows."""
    raise NotImplementedError


def first_year_cost(inp, share_to_person=None, volume_multiplier=1.0, call_multiplier=2.0):
    """Return a dict with the seven parts and the total, in USD, for the first year:
      1 model_calls    = monthly calls cost * call_multiplier * 12, where the monthly calls cost is
                         volume * (tokens_in * price_in + tokens_out * price_out) / 1,000,000
      2 build_team     = build_team_people * build_months * build_cost_per_person_month
      3 reviewers      = volume * share_to_person * minutes_per_reviewed_complaint / 60 * reviewer_cost_per_hour * 12
      4 hosting        = hosting_option_A_monthly * 12
      5 hcwa_staff     = hcwa_staff_hours_workshops_and_labelling * hcwa_staff_cost_per_hour
      6 change_work    = staff_to_train * training_cost_per_person
      7 support        = support_fte * support_cost_per_fte_month * 12
    volume = complaints_per_month_average * volume_multiplier. share_to_person defaults to the
    input share_sent_to_a_person. Keys: model_calls, build_team, reviewers, hosting, hcwa_staff,
    change_work, support, total. (Round nothing.)"""
    raise NotImplementedError


def later_year_cost(inp, share_to_person=None, volume_multiplier=1.0):
    """Running cost of each later year: model calls (call_multiplier 1), reviewers, hosting and support only."""
    raise NotImplementedError


if __name__ == "__main__":
    inp = load_inputs("data/cost_inputs.csv")
    for k, v in first_year_cost(inp).items():
        print(f"{k:12s} {v:12,.0f}")
    print("later year:", round(later_year_cost(inp)))
