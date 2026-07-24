import unittest
from pathlib import Path
from src.evaluate import evaluate, load_data
from src.matcher import score_pair, find_calendar_duplicates

DATA = Path(__file__).parents[1] / "data"

class MatcherTests(unittest.TestCase):
    def test_labeled_metrics_are_correct(self):
        metrics = evaluate(DATA)["cross_source"]
        self.assertEqual(metrics["precision"], 1.0)
        self.assertEqual(metrics["recall"], 0.625)
        self.assertEqual(metrics["f1"], 0.769)
    def test_malformed_date_is_parsed(self):
        crm, calendar, _ = load_data(DATA)
        record = {r["crm_id"]: r for r in crm}["CRM-1008"]
        event = {r["event_id"]: r for r in calendar}["CAL-A9"]
        self.assertTrue(score_pair(record, event).is_match)
    def test_known_duplicate_is_found(self):
        _, calendar, _ = load_data(DATA)
        found = {(d["record_a"], d["record_b"]) for d in find_calendar_duplicates(calendar)}
        self.assertIn(("CAL-A5", "CAL-A6"), found)

if __name__ == "__main__": unittest.main()
