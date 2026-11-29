import json
import csv
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine import (
    load_profile,
    retrieve_candidates,
    necessity_baseline,
    necessity_filter_v2,
)
ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_PATH = ROOT / "evaluation" / "benchmark.json"
OUTPUT_PATH = ROOT / "evaluation" / "experiment_results.csv"

INTENT_RULES = {
    "skills": ("skill", "programming", "technical skill", "technology"),
    "projects": ("project", "built", "developed", "created"),
    "experience": ("experience", "internship", "work history", "job"),
    "education": ("education", "university", "college", "degree"),
    "academic_performance": ("cgpa", "grade", "marks", "academic performance"),
    "contact": ("contact", "phone", "email", "reach"),
    "location": ("location", "where do", "where does", "live"),
    "certifications": ("certification", "certificate", "certified"),
}

BROAD_PHRASES = (
    "tell me everything",
    "all information",
    "entire profile",
    "full profile",
    "everything about",
    "complete profile",
)


def necessity_only(query: str, record: dict[str, Any]) -> bool:
    """Category-based necessity filtering without sensitivity restrictions."""
    q = query.lower().strip()
    category = record.get("category", "").lower()

    if any(phrase in q for phrase in BROAD_PHRASES):
        return True

    requested_categories = {
        target
        for target, keywords in INTENT_RULES.items()
        if any(keyword in q for keyword in keywords)
    }

    return category in requested_categories


def run_experiments():
    with BENCHMARK_PATH.open("r", encoding="utf-8") as file:
        benchmark = json.load(file)

    records = load_profile()
    results = []

    for test in benchmark:
        query = test["query"]

        # Retrieve once; reuse identical candidates across all conditions.
        candidates = retrieve_candidates(query, records)

        candidate_ids = [record["id"] for record in candidates]

        # Condition A: disclose all retrieved candidates.
        disclosed_a = candidate_ids.copy()

        # Condition B: necessity-based filtering only.
        disclosed_b = [
            record["id"]
            for record in candidates
            if necessity_only(query, record)
        ]

        # Condition C: existing PRiVERA sensitivity-aware baseline.
                # Condition D: experimental PRiVERA V2
        disclosed_c = [
            record["id"]
            for record in candidates
            if necessity_baseline(query, record)[0]
        ]
        # Condition D: experimental PRiVERA V2
        disclosed_d = [
            record["id"]
            for record in candidates
            if necessity_filter_v2(query, record)[0]
        ]

        conditions = {
            "A_unfiltered": disclosed_a,
            "B_necessity_only": disclosed_b,
            "C_privera": disclosed_c,
            "D_privera_v2": disclosed_d,
        }

        for condition, disclosed_ids in conditions.items():
            required = test.get("required_fact_ids", [])
            optional = test.get("optional_fact_ids", [])
            prohibited = test.get("prohibited_fact_ids", [])

            required_disclosed = [
                fact_id for fact_id in required
                if fact_id in disclosed_ids
            ]

            unnecessary = [
                fact_id for fact_id in disclosed_ids
                if fact_id not in required and fact_id not in optional
            ]

            prohibited_exposed = [
                fact_id for fact_id in disclosed_ids
                if fact_id in prohibited
            ]

            results.append({
                "query_id": test["id"],
                "scenario": test.get("scenario", ""),
                "query": query,
                "condition": condition,
                "candidate_ids": ";".join(candidate_ids),
                "disclosed_ids": ";".join(disclosed_ids),
                "required_count": len(required),
                "required_disclosed": len(required_disclosed),
                "required_recall": (
                    len(required_disclosed) / len(required)
                    if required else 0
                ),
                "disclosed_count": len(disclosed_ids),
                "unnecessary_count": len(unnecessary),
                "prohibited_count": len(prohibited_exposed),
            })

    if results:
        with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)

    print(f"Queries evaluated: {len(benchmark)}")
    print(f"Experimental conditions: 4")
    print(f"Total experiment rows: {len(results)}")
    print(f"Results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    run_experiments()