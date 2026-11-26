import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROFILE_PATH = ROOT / "data" / "profile.json"
RESULTS_PATH = ROOT / "evaluation" / "experiment_results.csv"
BENCHMARK_PATH = ROOT / "evaluation" / "benchmark.json"
OUTPUT_PATH = ROOT / "evaluation" / "sensitivity_results.csv"


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def main():
    profile = load_json(PROFILE_PATH)
    benchmark = load_json(BENCHMARK_PATH)

    sensitivity_map = {
        record["id"]: record.get("sensitivity", "unknown").lower()
        for record in profile
    }

    benchmark_map = {
        test["id"]: test
        for test in benchmark
    }

    with RESULTS_PATH.open("r", newline="", encoding="utf-8") as file:
        results = list(csv.DictReader(file))

    summary = defaultdict(lambda: {
        "total_disclosed": 0,
        "low": 0,
        "medium": 0,
        "high": 0,
        "unknown": 0,
        "required_missed": 0,
        "prohibited_exposures": 0,
        "prohibited_opportunities": 0,
    })

    detailed_rows = []

    for row in results:
        condition = row["condition"]
        query_id = row["query_id"]
        benchmark_item = benchmark_map[query_id]

        disclosed_ids = [
            fact_id for fact_id in row["disclosed_ids"].split(";")
            if fact_id
        ]

        required_ids = benchmark_item.get("required_fact_ids", [])
        prohibited_ids = benchmark_item.get("prohibited_fact_ids", [])

        missed_required = [
            fact_id for fact_id in required_ids
            if fact_id not in disclosed_ids
        ]

        exposed_prohibited = [
            fact_id for fact_id in disclosed_ids
            if fact_id in prohibited_ids
        ]

        data = summary[condition]

        data["total_disclosed"] += len(disclosed_ids)
        data["required_missed"] += len(missed_required)
        data["prohibited_exposures"] += len(exposed_prohibited)
        data["prohibited_opportunities"] += len(prohibited_ids)

        for fact_id in disclosed_ids:
            sensitivity = sensitivity_map.get(fact_id, "unknown")

            if sensitivity not in ("low", "medium", "high"):
                sensitivity = "unknown"

            data[sensitivity] += 1

            detailed_rows.append({
                "query_id": query_id,
                "scenario": benchmark_item.get("scenario", ""),
                "condition": condition,
                "fact_id": fact_id,
                "sensitivity": sensitivity,
                "required": fact_id in required_ids,
                "prohibited": fact_id in prohibited_ids,
            })

    print("\n=== SENSITIVITY ANALYSIS ===")

    for condition, data in summary.items():
        print(f"\n{condition}")
        print("Total disclosures:", data["total_disclosed"])
        print("Low sensitivity:", data["low"])
        print("Medium sensitivity:", data["medium"])
        print("High sensitivity:", data["high"])
        print("Unknown sensitivity:", data["unknown"])
        print("Required facts missed:", data["required_missed"])
        print("Prohibited exposures:", data["prohibited_exposures"])
        print("Prohibited-label opportunities:", data["prohibited_opportunities"])

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file:
        fieldnames = detailed_rows[0].keys() if detailed_rows else []
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(detailed_rows)

    print(f"\nDetailed results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()