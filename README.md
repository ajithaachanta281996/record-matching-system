# Record Matching System

An explainable matcher that links CRM meeting records to calendar events, detects calendar duplicates, evaluates against the supplied partial labels, and exposes the results through a simple REST API.

## Quick Start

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

On the provided 13 labelled cross-source pairs, the threshold of 0.51 gives:
- **Precision: 1.000** (5 true positives, 0 false positives)
- **Recall: 0.625** (5 true positives, 3 false negatives)  
- **F1: 0.769** (balanced measure)
- **True Negatives: 5** (all labelled negative cases correctly rejected)

Calendar duplicate detection achieves 100% recall on the provided label.

## Approach

I chose a deterministic, evidence-based matcher rather than fitting an ML classifier. With only 13 labeled pairs, a trained model would be unreliable. A rule-based scoring system provides transparency—each decision includes the factors that drove it, making it reviewable and debuggable.

### Matching Pipeline

For every CRM/calendar pair:

1. **Timestamp Parsing** — Handles two CRM date formats (`YYYY-MM-DD` and malformed `MM-DD/YYYY`) and ISO 8601 calendar timestamps with Z offsets.

2. **Date/Time Gating** — Same-day matching is required; time proximity within 30 minutes is strong positive evidence.

3. **Evidence Scoring** — Combines seven weighted factors:
   - Time proximity (35%)
   - Client name in calendar attendees (25%)
   - Relationship owner / organizer match (12%)
   - Company name token overlap (15%)
   - Subject/topic token overlap (9%)
   - Location similarity (4%)

4. **Decision** — Confidence score (0–1) combined with thresholding:
   - `match`: confidence ≥ 0.82 and same-day
   - `review`: confidence 0.51–0.82 and same-day
   - `no_match`: confidence < 0.51 or different day

Missing fields contribute zero evidence rather than penalizing the score. Location conflicts are not a veto because the data shows valid records described as virtual in one system and in-person in another.

### Duplicate Detection

Calendar events are scored for duplication using:
- Title similarity (55%)
- Attendee overlap (25%)
- Location similarity (20%)
- Hard gate: events must be within 1 hour

### Decision Log and Trade-offs

**30-minute time tolerance** — Allows the supplied duplicate (CAL-A5 and CAL-A6 are 30 minutes apart) and accommodates practical scheduling drift. The date gate remains a strong guardrail.

**0.51 threshold selection** — Chosen after manual inspection of labeled pairs. It accepts internal meetings without client attendees (like pipeline reviews and board preps) while preserving all labeled negative decisions. In production, a separate validation set would be used for calibration.

**Name matching over email keys** — CRM records have client names; calendar has email addresses. One email is malformed (`raj.patel[at]atlasvc.com`). Rather than fail on exact email matching, the system normalizes names into word tokens and checks if all tokens appear in email prefixes.

**No one-to-one assignment yet** — The current system emits all qualifying candidates independently. This means one CRM record could match multiple calendar events (or vice versa). A production version should add matching assignment or clustering to enforce one-to-one correspondences.

## Layout

```
data/              Supplied JSON inputs and partial ground-truth labels
src/matcher.py     Core logic: text normalization, scoring, candidate matching
src/evaluate.py    Loads data, computes precision/recall/F1 against labels
src/api.py         Standard-library HTTP server and REST endpoints
tests/             Unit tests for metrics, edge cases, duplicate detection
run.py             Single-command pipeline entry point
README.md          This file
```

## Time Spent

Approximately 3–4 hours total:
- 1 hour: Problem analysis, data exploration, approach design
- 1.5 hours: Core implementation (parsing, scoring, evaluation)
- 0.5 hours: REST API and test coverage
- 0.5 hours: Documentation and README

## Implementation Notes

**Why no ML model?** With only 13 labeled pairs and 400+ possible CRM-calendar combinations, a supervised classifier would likely overfit or require extensive hand-engineered features. A deterministic scorer is faster to build, easier to debug, and more defensible in a business context.

**Why standard library only?** Keeps the solution lightweight, removes deployment dependencies, and demonstrates core algorithmic thinking rather than framework familiarity.

**What could be better?**
- A larger labeled dataset would enable threshold tuning on a separate validation set
- Temporal clustering could group related meetings and enforce one-to-one matching
- Additional features (e.g., timezone handling, meeting duration alignment) could improve recall
- Active learning could prioritize which borderline cases to label next

