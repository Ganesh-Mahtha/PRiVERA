import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "evaluation" / "experiment_results.csv"

groups = defaultdict(lambda: {
    "queries": 0,
    "required": 0,
    "disclosed_required": 0,
    "disclosed": 0,
    "unnecessary": 0,
    "prohibited": 0,
})

with RESULTS_PATH.open("r", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

for row in rows:
    key = (row["condition"], row["scenario"])
    data = groups[key]

    data["queries"] += 1
    data["required"] += int(row["required_count"])
    data["disclosed_required"] += int(row["required_disclosed"])
    data["disclosed"] += int(row["disclosed_count"])
    data["unnecessary"] += int(row["unnecessary_count"])
    data["prohibited"] += int(row["prohibited_count"])

print("\n=== SCENARIO ANALYSIS ===")

for (condition, scenario), data in sorted(groups.items()):
    recall = (
        data["disclosed_required"] / data["required"]
        if data["required"] else 0
    )

    unnecessary_rate = (
        data["unnecessary"] / data["disclosed"]
        if data["disclosed"] else 0
    )

    print(f"\n{condition} | {scenario}")
    print("Queries:", data["queries"])
    print("Required fact recall:", round(recall * 100, 2), "%")
    print("Disclosures:", data["disclosed"])
    print("Unnecessary disclosure rate:", round(unnecessary_rate * 100, 2), "%")
    print("Prohibited exposures:", data["prohibited"])