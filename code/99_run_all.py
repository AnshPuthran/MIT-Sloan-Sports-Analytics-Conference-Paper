"""99_run_all.py: rebuild every table and figure of the v3 paper from the cached data.

Run from anywhere:  python3 code/99_run_all.py            (analysis only; uses data/ and data/raw_html/)
                    python3 code/99_run_all.py --collect  (also re-collects Transfermarkt pages: slow, needs network, polite 2.5 s delay)
The raw Transfermarkt pages are not distributed with the repository; without them use the derived tables in data/tm/ and skip step 14.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COLLECT = ["12_club_ids.py", "12b_pick_ids.py", "13_collect.py data/tm/ids_group24.csv", "13_collect.py data/tm/ids_mco.csv",
           "16_controls.py", "13_collect.py data/tm/ids_controls.csv", "13b_verify_ids.py"]
STEPS = [  # three-group (24-club) analysis from the original hand-compiled export: robustness
         "01_clean.py", "02_reconcile_abstract.py", "03a_spells.py", "03_pricing.py", "04_loans.py", "05_flows.py", "07_paper_numbers.py",
         "08_dyads.py", "09_event_study.py", "10_loan_ml.py",
         # club outcomes around MCO membership
         "14_build_tm.py", "15_phases.py", "17_did.py", "20_exit.py",
         # network analyses on all groups
         "18_build_ext.py", "19_run_extended.py",
         # figures
         "21_v3_figures.py"]
steps = (COLLECT if "--collect" in sys.argv else []) + STEPS
for s in steps:
    print(f"\n===== {s} =====", flush=True)
    parts = s.split()
    r = subprocess.run([sys.executable, "-W", "ignore", "-I", os.path.join(HERE, parts[0])] + parts[1:], cwd=os.path.dirname(HERE))
    if r.returncode != 0:
        sys.exit(f"FAILED at {s}")
print("\nAll steps completed.")
