# Step 10B: run the whole pipeline with one command.
#
# Run from anywhere, with the project environment active (.venv):
#     python run_all.py            full run (about 20 to 25 minutes)
#     python run_all.py --quick    skips the slow comparisons (about 5 minutes)
#
# What it does, in this order:
#   1. checks that the input files are there
#   2. loads the database from the MIMIC-IV demo files and checks the status mapping
#   3. tests the ontologies, builds the graphs v1 and v2 and tests them
#   4. runs the SQL queries and checks them against the raw files
#   5. (full run only) compares SQL and SPARQL for all 12 questions
#   6. creates the evaluation tables and the final table
#
# It stops at the first step that fails and shows the end of that step's output.
# The complete output of every step is written to run_all.log (not tracked by Git).
#
# Note: the steps rewrite files in docs/ and results/. Numbers that are counts
# stay the same when the results reproduce. Lines with times (seconds) differ.

import importlib.metadata
import os
import subprocess
import sys
import time

PROJECT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT)

quick = "--quick" in sys.argv

PYTHON = sys.executable
PYTEST = [PYTHON, "-m", "pytest", "-q"]

# Each step: (name, command, slow?)
# "slow" steps are skipped with --quick.
STEPS = [
    ("Load the database and write the inspection report", [PYTHON, "etl/inspect_demo.py"], False),
    ("Check the status mapping",                          [PYTHON, "etl/check_status_mapping.py"], False),
    ("List the most frequent lab items",                  [PYTHON, "etl/top_lab_items.py"], False),
    ("Test ontology v1",                                  PYTEST + ["tests/test_ontology.py"], False),
    ("Test ontology v2",                                  PYTEST + ["tests/test_ontology_v2.py"], False),
    ("Build graph v1",                                    [PYTHON, "etl/build_graph.py"], False),
    ("Test graph v1",                                     PYTEST + ["tests/test_graph.py"], False),
    ("Build graph v2",                                    [PYTHON, "etl/build_graph_v2.py"], False),
    ("Test graph v2",                                     PYTEST + ["tests/test_graph_v2.py"], False),
    ("Run the SQL queries CQ1-CQ9",                       [PYTHON, "etl/run_sql.py"], False),
    ("Check the SQL answers against the raw files",       [PYTHON, "etl/check_raw.py"], False),
    ("Check H1-H3 against the raw files",                 [PYTHON, "etl/check_raw_heldout.py"], False),
    ("Compare SQL and SPARQL, ontology v1 (CQ1-CQ9)",     PYTEST + ["tests/test_cq.py"], True),
    ("Compare SQL and SPARQL, ontology v2 (CQ1-CQ9)",     PYTEST + ["tests/test_cq_v2.py"], True),
    ("Compare SQL and SPARQL, held-out questions H1-H3",  PYTEST + ["tests/test_heldout_v2.py"], True),
    ("Evidence for the gap analysis (CQ8, CQ9)",          [PYTHON, "etl/check_gap_evidence.py"], True),
    ("Summary of the evaluation of v1",                   [PYTHON, "etl/summarize_evaluation.py"], False),
    ("Write the evaluation table of v2",                  [PYTHON, "etl/make_evaluation_v2.py"], False),
    ("Summary of the evaluation of v1 and v2",            [PYTHON, "etl/summarize_evaluation_v2.py"], False),
    ("Write the final evaluation table",                  [PYTHON, "etl/make_final_table.py"], False),
]

REQUIRED_FILES = [
    "data/raw/demo/admissions.csv.gz",
    "data/raw/demo/icustays.csv.gz",
    "data/raw/demo/labevents.csv.gz",
    "data/raw/demo/emar.csv.gz",
    "data/raw/demo/d_labitems.csv.gz",
    "etl/emar_status_mapping.csv",
    "ontology/ontology_v1.ttl",
    "ontology/ontology_v2.ttl",
    "results/evaluation_v1.csv",
]


def check_input_files():
    missing = []
    for path in REQUIRED_FILES:
        if not os.path.exists(path):
            missing.append(path)
    if missing:
        print("These input files are missing:")
        for path in missing:
            print("   " + path)
        print("The MIMIC-IV demo files must be downloaded and put into data/raw/demo/ (see README.md).")
        sys.exit(1)
    print("Input files: all found.")


def check_scripts():
    """Every script and test that a step needs must exist (found before anything runs)."""
    missing = []
    for name, command, slow in STEPS:
        for argument in command:
            if argument.endswith(".py") and argument != "run_all.py":
                if not os.path.exists(argument) and argument not in missing:
                    missing.append(argument)
    if missing:
        print("These scripts or tests are missing:")
        for path in missing:
            print("   " + path)
        sys.exit(1)
    print("Scripts and tests: all found.")


def check_versions():
    """Compare the installed packages with requirements.txt and warn if they differ."""
    print(f"Python {sys.version.split()[0]}")
    for line in open("requirements.txt", encoding="utf-8"):
        line = line.strip()
        if line == "" or line.startswith("#"):
            continue
        name, wanted = line.split("==")
        try:
            installed = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            installed = "not installed"
        note = "" if installed == wanted else f"   <-- requirements.txt says {wanted}"
        print(f"   {name} {installed}{note}")


print("Run of the whole pipeline" + (" (quick mode)" if quick else " (full)"))
print("=" * 60)
check_versions()
check_input_files()
check_scripts()
print()

log = open("run_all.log", "w", encoding="utf-8")
environment = dict(os.environ)
environment["PYTHONIOENCODING"] = "utf-8"

results = []          # (name, status, seconds)
started_all = time.time()
failed = False

number = 0
for name, command, slow in STEPS:
    number += 1
    label = f"[{number:2d}/{len(STEPS)}] {name}"

    if slow and quick:
        print(f"{label}: skipped (quick mode)")
        results.append((name, "skipped", 0))
        continue

    print(f"{label} ...", flush=True)
    started = time.time()
    done = subprocess.run(command, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=environment)
    seconds = time.time() - started

    log.write("=" * 70 + "\n")
    log.write(f"{label}\n{' '.join(command)}\n\n")
    log.write(done.stdout + done.stderr + "\n")

    if done.returncode == 0:
        print(f"       ok ({seconds:.0f} s)")
        results.append((name, "ok", seconds))
    else:
        print(f"       FAILED ({seconds:.0f} s). End of the output:")
        lines = (done.stdout + done.stderr).splitlines()
        for line in lines[-15:]:
            print("       | " + line)
        results.append((name, "FAILED", seconds))
        failed = True
        break

log.close()

print()
print("=" * 60)
for name, status, seconds in results:
    print(f"{status:8s} {seconds:6.0f} s   {name}")
print("=" * 60)
total = time.time() - started_all
if failed:
    print(f"STOPPED at the first failed step after {total / 60:.1f} minutes. Full output: run_all.log")
    sys.exit(1)
if quick:
    print(f"All steps that were run passed ({total / 60:.1f} minutes). "
          "The slow comparisons were skipped; run without --quick for the full check.")
else:
    print(f"All {len(STEPS)} steps passed ({total / 60:.1f} minutes). Full output: run_all.log")
