
import json
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
)

from app.schemas import LeadInput
from app.qualifier import heuristic_qualification
from app.scoring import score_lead

LABELS = ["Hot", "Warm", "Cold"]


def cases():
    return json.loads(
        Path("data/synthetic_leads.json").read_text(encoding="utf-8")
    )


def baseline_timeline_points(value):
    if not value:
        return 0
    v = value.lower()

    if any(x in v for x in ["today", "tomorrow", "this week", "within 7", "7 days"]):
        return 30
    if any(x in v for x in ["within 30", "this month", "2 weeks"]):
        return 25
    if any(x in v for x in ["next month", "within 90", "3 months"]):
        return 15
    if any(x in v for x in ["later", "6 months", "next year"]):
        return 5
    return 10


def baseline_predict(lead, q):
    budget = 20 if (q.budget or lead.budget) else 0
    timeline = baseline_timeline_points(q.timeline or lead.timeline)

    intent = {
        "ready_to_buy": 25,
        "requesting_quote": 22,
        "researching": 14,
        "general": 8,
        "unknown": 0,
    }.get(q.intent, 0)

    completeness = (
        (5 if lead.name else 0)
        + (5 if lead.email else 0)
        + (5 if lead.phone else 0)
    )

    total = min(100, budget + timeline + intent + completeness)

    if (
        q.opt_out or q.sensitive_flag or q.human_requested
        or q.confidence < 0.45
    ):
        return "Cold"

    if total >= 70 and lead.consent and (lead.email or lead.phone):
        return "Hot"
    if total >= 40:
        return "Warm"
    return "Cold"


def evaluate_model(data, predictor):
    truth = [item["expected"] for item in data]
    predictions = []

    for item in data:
        lead = LeadInput.model_validate(item["payload"])
        qualification = heuristic_qualification(lead)
        predictions.append(predictor(lead, qualification))

    return {
        "accuracy": accuracy_score(truth, predictions),
        "confusion_matrix": confusion_matrix(
            truth, predictions, labels=LABELS
        ).tolist(),
        "classification_report": classification_report(
            truth,
            predictions,
            labels=LABELS,
            output_dict=True,
            zero_division=0,
        ),
        "errors": [
            {
                "id": item["id"],
                "expected": item["expected"],
                "predicted": prediction,
                "note": item["note"],
            }
            for item, prediction in zip(data, predictions)
            if item["expected"] != prediction
        ],
    }


def main():
    data = cases()

    report = {
        "dataset_size": len(data),
        "class_order": LABELS,
        "evaluation_note": (
            "Synthetic labelled dataset. Both scoring policies use "
            "the same heuristic extraction; this comparison isolates "
            "the scoring-policy change and is not production accuracy."
        ),
        "baseline_scoring": evaluate_model(data, baseline_predict),
        "improved_scoring": evaluate_model(
            data, lambda lead, q: score_lead(lead, q).category
        ),
    }

    Path("reports").mkdir(exist_ok=True)
    Path("reports/evaluation_report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    for name in ["baseline_scoring", "improved_scoring"]:
        result = report[name]
        print(
            name,
            "accuracy:",
            round(result["accuracy"], 3),
        )

    print("Saved reports/evaluation_report.json")


if __name__ == "__main__":
    main()