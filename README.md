# Competency questions for a lightweight clinical event ontology (MIMIC-IV demo)

Code and results for the master's thesis of Kamrun Nahar (Software Language
Engineering, supervisor Prof. Ralf Lämmel).

The project tests a small ontology for clinical events with competency questions.
Nine development questions (CQ1 to CQ9) are answered with SQL on the MIMIC-IV
demo data and with SPARQL on an RDF graph. Where a question cannot be answered,
the cause is analysed, and the ontology is extended (v1 to v2). Three held-out
questions (H1 to H3) test the extended ontology.

## Key results

|                                     | Ontology v1     | Ontology v2 |
| ----------------------------------- | --------------- | ----------- |
| Development questions answered      | 7 of 9 (77.8 %) | 9 of 9      |
| SQL and SPARQL give the same result | 7 of 7 possible | 9 of 9      |
| Held-out questions answered         | not run         | 3 of 3      |

- In the evaluation, the held-out questions were run only on v2. In the thesis
  revision, the unchanged queries were also run on v1, after both versions were
  frozen (`pytest tests\test_heldout_v1.py` after `run_all.py`): 3 of 3, with
  the same answers as on v2 (`results/heldout_comparison_v1.csv`).
- v2 adds three properties: hasReferenceRangeLower, hasReferenceRangeUpper
  (lab events) and hasHospitalExpiryStatus (admissions). 8 classes, 13 properties.
- Every answer is checked three ways: SQL, SPARQL, and a plain Python
  recomputation from the raw files.
- Full tables: `docs/final_evaluation.md`, `docs/evaluation_v1_summary.md`,
  `docs/evaluation_v2_summary.md`.

## Requirements

- Python 3.12 (tested with 3.12.10), Windows with PowerShell
- Packages: duckdb 2.0.0, rdflib 7.6.0, pytest 9.2.0, numpy 2.5.4, pandas 3.1.0
  (`requirements.txt`; `requirements-lock.txt` lists all installed packages)

## Data (not part of this repository)

The MIMIC-IV data are not included. Get the open **MIMIC-IV Clinical Database
Demo** from PhysioNet (https://physionet.org/content/mimic-iv-demo/) and read its
licence there. Put the `.csv.gz` files of the folders `hosp` and `icu` in
`data/raw/demo/` (the file names must stay as they are; `run_all.py` lists the
files it needs and says which one is missing).

Version used: MIMIC-IV Clinical Database Demo 2.2 (ODbL v1.0), downloaded 2026-10-31.

## How to run

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_all.py
```

`run_all.py` runs all 20 steps in order and stops at the first failure. It takes
about 15 minutes. `python run_all.py --quick` skips the four slow steps (the
SQL against SPARQL comparisons and the gap evidence) and takes about 5 minutes.
The output is also written to `run_all.log`.

After a run, `git status` may show changes in `docs/etl_report*.md` and
`results/cq_comparison_*.csv`. These are only run times (seconds). All counts,
statuses and answers are identical on every run.

## Folder map

| Folder or file                      | Content                                                                                                                     |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `run_all.py`                        | runs the whole pipeline                                                                                                     |
| `etl/`                              | scripts: load the database, build the RDF graphs, run the queries, check against the raw files, write the evaluation tables |
| `ontology/`                         | `ontology_v1.ttl` (tag `v1-frozen`), `ontology_v2.ttl` (tag `v2-frozen`)                                                    |
| `queries/sql/`                      | SQL queries CQ01 to CQ09 and H1 to H3 (their answers are the SQL reference results)                                         |
| `queries/sparql/`                   | SPARQL queries for ontology v1                                                                                              |
| `queries/sparql_v2/`                | SPARQL queries for ontology v2                                                                                              |
| `tests/`                            | pytest tests for the ontologies, the graphs and the answers                                                                 |
| `results/`                          | comparison tables (SQL against SPARQL, SQL against raw files), evaluation tables                                            |
| `docs/`                             | questions, decisions, protocol, gap analysis, change log, ETL rules and reports, final evaluation                           |
| `data/`, `database/`, `rdf_graphs/` | created locally, not committed                                                                                              |

Start reading with `docs/final_evaluation.md`. The decisions behind the queries
are in `docs/query_decisions.md` and `docs/heldout_decisions.md`, the reasons
for the ontology change are in `docs/gap_analysis.md` and
`docs/ontology_changelog.md`.

## Limits

- The data are the MIMIC-IV demo: 100 patients, 275 admissions. Other data may
  show other gaps.
- Nine development questions and three held-out questions are a small sample.
- Two samples of the full MIMIC-IV v3.1 data (100 and 500 patients) were also
  tested, without changing the ontologies, the queries or the tests. All 20
  steps passed, and the results are the same as on the demo: on v1, CQ1 to CQ7
  match and CQ8 and CQ9 cannot be written; on v2, all nine development and three
  held-out questions match. This does not show that no other gap exists in the
  full data. A check of the whole medication file (`emar`, 42,808,593 records)
  found 29 status texts that are not in the status mapping (30,750 records,
  0.07 %). The full data need credentialed PhysioNet access, so this test is not
  part of this repository; it is described in the thesis.
- The queries, the checks and the analysis were prepared by one author. The
  held-out questions were written by the author and were not reviewed by
  another person.
- SPARQL 1.1 has no standard way to subtract two timestamps. H2 therefore uses
  an extension of RDFLib (`?later - ?earlier`). This is a limit of the query
  language and the tool, not of the ontology.
- Lab events and medication records without an admission number are not linked
  to any admission and are not counted (source-data limitation).
- Run times differ from run to run and from machine to machine.

## Licences and credits

- MIMIC-IV: follow the licence and terms of use on PhysioNet. Do not publish the
  data.
- LOINC codes (used for the lab items): LOINC is copyrighted by Regenstrief
  Institute, Inc. and is used under the LOINC licence (https://loinc.org/license/).
