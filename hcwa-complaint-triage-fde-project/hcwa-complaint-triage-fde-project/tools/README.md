# Optional helper scripts
You can do every task in a spreadsheet. These scripts are provided for learners who prefer Python 3 (no extra libraries needed).

- `python tools/metrics.py` prints accuracy, precision, recall and F1 for each category, and accuracy by language and channel, from `data/test_set_results.csv`.
- `python tools/baseline_stats.py` prints the baseline numbers from `data/baseline_dispatch_times.csv` (median, rerouted share, late P1 share). Read the code and check that the exclusions match your method note.

Run them from the project's main folder.
