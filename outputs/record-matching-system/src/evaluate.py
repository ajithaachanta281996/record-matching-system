from __future__ import annotations

import json
from pathlib import Path
from .matcher import score_pair, find_calendar_duplicates


def load_data(data_dir: str | Path):
    root = Path(data_dir)
    return (json.loads((root / "crm_events.json").read_text(encoding="utf-8")), json.loads((root / "calendar_events.json").read_text(encoding="utf-8")), json.loads((root / "evaluation_labels.json").read_text(encoding="utf-8")))


def evaluate(data_dir: str | Path) -> dict:
    crm, calendar, labels = load_data(data_dir)
    crm_by_id, cal_by_id = ({r["crm_id"]: r for r in crm}, {r["event_id"]: r for r in calendar})
    y_true, y_pred = [], []
    details = []
    for label in labels["cross_source_pairs"]:
        prediction = score_pair(crm_by_id[label["crm_id"]], cal_by_id[label["calendar_id"]])
        actual = label["match"]
        y_true.append(actual); y_pred.append(prediction.is_match)
        details.append({"crm_id": label["crm_id"], "calendar_id": label["calendar_id"], "actual": actual, "predicted": prediction.is_match, "confidence": prediction.confidence})
    tp = sum(a and p for a, p in zip(y_true, y_pred)); fp = sum(not a and p for a, p in zip(y_true, y_pred)); fn = sum(a and not p for a, p in zip(y_true, y_pred)); tn = sum(not a and not p for a, p in zip(y_true, y_pred))
    duplicate_predictions = find_calendar_duplicates(calendar)
    expected_duplicates = {(x["record_a"], x["record_b"]) for x in labels["intra_source_duplicates"]}
    found_duplicates = {(x["record_a"], x["record_b"]) for x in duplicate_predictions}
    return {"cross_source": {"labeled_pairs": len(y_true), "true_positive": tp, "false_positive": fp, "false_negative": fn, "true_negative": tn, "precision": round(tp / (tp + fp), 3) if tp + fp else 0, "recall": round(tp / (tp + fn), 3) if tp + fn else 0, "f1": round(2 * tp / (2 * tp + fp + fn), 3) if 2 * tp + fp + fn else 0, "details": details}, "calendar_duplicates": {"expected": sorted(expected_duplicates), "predicted": duplicate_predictions, "recall_on_labeled": round(len(expected_duplicates & found_duplicates) / len(expected_duplicates), 3)}}
