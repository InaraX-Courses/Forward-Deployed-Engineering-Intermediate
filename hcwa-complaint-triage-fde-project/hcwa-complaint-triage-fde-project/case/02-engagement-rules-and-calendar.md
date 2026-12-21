# 02 Engagement rules, calendar and release rules
> **Fictional case.** Harbor City Water Authority, its people, systems, numbers and data are invented for this course. Do not use real customer data or real credentials anywhere in this project.

## The calendar
| Item | Rule or date |
|---|---|
| Pilot districts | District 3 and District 4 |
| Pilot go-live | Monday 12 April 2027 |
| Change Board meets | Second and fourth Wednesday of every month (see data/change_board_calendar.csv) |
| Submissions to the Change Board close | Five days before the meeting (the Friday before) |
| Approval needed before go-live | At least 14 days before the go-live date |
| Existing-vendor contract extension | About 2 weeks |
| New vendor onboarding | 6 to 8 weeks |

## The Change Board template: four risk categories
1. Service impact: what happens to complaint handling if this fails.
2. Data impact: what data is touched, moved or stored.
3. Security impact: new identities, permissions, connections.
4. Rollback difficulty: how fast and how hard it is to go back.

## Release rules for any change to prompts, rules or the model
- Run the full 200-case test set before every release.
- Overall category accuracy may not fall by more than **2 points**.
- Recall for every serious (P1) category (Major leak, Water quality, Sewer overflow) may **not fall at all**.
- A release that breaks either rule is blocked.

## Working constraints
- The FieldFlow test environment and the AquaBill test gateway can only be reached from inside the HCWA network. There is no remote access to them.
- District offices work 07:30 to 15:30 on weekdays. Dispatchers are busiest between 08:00 and 11:00.
- Live system credentials take about 12 days to issue and need security sign-off.
- HCWA's Chief Information Security Officer will hold a security review before any live use.
- You may not use real complaint data outside HCWA's network. The data in this project is fictional.
- Your team of three works from your own office, in a different city, a one-hour flight away.
