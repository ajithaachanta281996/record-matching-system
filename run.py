"""Run pipeline and print matches, duplicates, and labelled evaluation."""
import argparse, json
from src.evaluate import load_data, evaluate
from src.matcher import predict_all, find_calendar_duplicates

parser = argparse.ArgumentParser(); parser.add_argument("--data-dir", default="data"); args = parser.parse_args()
crm, calendar, _ = load_data(args.data_dir)
print(json.dumps({"matches": [p.to_dict() for p in predict_all(crm, calendar)], "calendar_duplicates": find_calendar_duplicates(calendar), "evaluation": evaluate(args.data_dir)}, indent=2))
