"""19_run_extended.py: run the transfer-network and pricing analyses on the extended data set (all MCO clubs), writing to output_ext/.
Needs 18_build_ext.py first.  Environment: MCO_DATA=ext, MCO_NPERM=200 (permutation draws, to keep run time reasonable).
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
env = dict(os.environ, MCO_DATA="ext", MCO_NPERM="200")
for s in ["03a_spells.py", "03_pricing.py", "04_loans.py", "05_flows.py", "08_dyads.py", "09_event_study.py", "10_loan_ml.py"]:
    print(f"\n===== [ext] {s} =====", flush=True)
    r = subprocess.run([sys.executable, "-W", "ignore", "-I", os.path.join(HERE, s)], env=env)
    if r.returncode != 0: sys.exit(f"FAILED at {s}")
print("\nExtended analyses completed.")
