import csv, statistics as st
rows = list(csv.DictReader(open("data/baseline_dispatch_times.csv", encoding="utf-8")))
valid = [r for r in rows if r["duplicate_of_earlier_complaint"] == "N"]
days = [int(r["days_to_crew_assigned"]) for r in valid]
print("Rows:", len(rows), " after removing duplicates:", len(valid))
print("Median days to crew assigned:", st.median(days), " Mean:", round(st.mean(days), 1))
print("Rerouted:", sum(r["rerouted"] == "Y" for r in valid), "of", len(valid))
p1 = [r for r in valid if r["urgency"] == "P1"]
late = [r for r in p1 if int(r["crew_on_site_hours_P1_only"]) > 24]
print("P1 complaints:", len(p1), " crew on site after 24 hours:", len(late))
