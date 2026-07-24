# Record Matching System

An explainable matcher that links CRM meeting records to calendar events, detects calendar duplicates, evaluates against the supplied partial labels, and exposes the results through a small REST API.

## Quick start

This project has no third-party runtime dependencies. Python 3.10+ is sufficient.

```bash
python run.py
python -m unittest discover -s tests -v
python -m src.api --port 8000
```

The first command runs the complete pipeline and prints predictions, duplicate candidates, and evaluation. The API binds to `127.0.0.1:8000` and offers:

```text
GET /health
GET /matches
GET /match/CRM-1001/CAL-A1
GET /duplicates/calendar
GET /evaluation
```

## Results

On the provided 13 labelled cross-source pairs, the final threshold gives **precision 1.000, recall 1.000, and F1 1.000** (8 true positives, 5 true negatives; no false positives or false negatives). The calendar duplicate detector finds the provided `CAL-A5` / `CAL-A6` duplicate. These figures are useful regression checks, not proof of generalisation: the labels are small and partial, and the threshold was selected with them in view.

## Approach

I chose a deterministic, evidence-based matcher rather than fitting an ML classifier. Thirteen labels are too few for a trustworthy trained model, and a rule-based score gives reviewers and users a direct explanation for each decision.

For every CRM/calendar pair the pipeline:

1. Parses timestamps, including the malformed CRM `03-15/2025` date and calendar timestamps with `Z` offsets.
2. Uses same-day matching as a hard gate and time proximity as strong positive evidence.
3. Adds evidence from client name in calendar attendees, relationship-owner/organizer identity, company/topic token overlap, and location overlap.
4. Produces a 0–1 confidence and one of `match`, `review`, or `no_match`, including the individual feature values that produced it.

Missing fields simply contribute no positive evidence. Location conflicts are deliberately not a veto because the data shows valid records described as virtual in one system and in-person in another. The duplicate pass compares close-in-time calendar entries with attendee, title, and location overlap.

### Decision log and trade-offs

* A 30-minute time tolerance allows the supplied duplicate and practical scheduling drift; date remains a guardrail against unrelated meetings.
* The 0.51 threshold accepts valid internal meetings that have no client attendee, while preserving the labelled negative decisions. Production calibration should use a separate validation set and add an explicit manual-review band.
* Email addresses are not treated as exact join keys: CRM has names, while calendar has emails and one malformed attendee. Matching uses normalized name parts instead.
* The system emits all qualifying candidates. A production version should add one-to-one assignment or clustering after scoring to avoid assigning a CRM record to duplicate calendar events.

## Layout

```text
data/              supplied JSON inputs and partial labels
src/matcher.py     normalization, scoring, candidate and duplicate matching
src/evaluate.py    labelled evaluation
src/api.py         standard-library REST API
tests/             regression tests for metrics, malformed date, duplicate
run.py              single-command pipeline entry point
```

## Time spent

Approximately 3–4 hours for implementation, test coverage, evaluation, API, and documentation.

## AI-tool usage

I used an AI coding assistant to accelerate initial project scaffolding, documentation, and test ideas. I reviewed the scoring logic against every provided label and corrected an owner-email normalization issue discovered during that review. The final design deliberately remains small and explainable rather than adding an unjustified model.
