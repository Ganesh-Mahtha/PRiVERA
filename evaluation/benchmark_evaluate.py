import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine import run_privera

BENCHMARK_PATH = ROOT / "evaluation" / "benchmark.json"
OUTPUT_PATH = ROOT / "evaluation" / "benchmark_results.csv"

with BENCHMARK_PATH.open("r", encoding="utf-8") as f:
    benchmark = json.load(f)

rows = []

total_required = 0
total_required_disclosed = 0
total_required_retrieved = 0
total_disclosed = 0
total_unnecessary = 0
total_optional = 0
total_prohibited = 0
total_prohibited_opportunities = 0

for test in benchmark:
    result = run_privera(test["query"])

    required = set(test["required_fact_ids"])
    optional = set(test["optional_fact_ids"])
    prohibited = set(test["prohibited_fact_ids"])

    disclosed = {fact["id"] for fact in result["disclosed"]}
    retrieved = {fact["id"] for fact in result["candidates"]}

    required_disclosed = required & disclosed
    required_retrieved = required & retrieved
    optional_disclosed = optional & disclosed
    prohibited_disclosed = prohibited & disclosed

    unnecessary = disclosed - required - optional

    recall = (
        len(required_disclosed) / len(required)
        if required else None
    )

    retrieval_coverage = (
        len(required_retrieved) / len(required)
        if required else None
    )

    rows.append({
        "id": test["id"],
        "scenario": test["scenario"],
        "query": test["query"],
        "required_ids": ";".join(sorted(required)),
        "disclosed_ids": ";".join(sorted(disclosed)),
        "retrieved_ids": ";".join(sorted(retrieved)),
        "required_disclosed_ids": ";".join(sorted(required_disclosed)),
        "optional_disclosed_ids": ";".join(sorted(optional_disclosed)),
        "unnecessary_ids": ";".join(sorted(unnecessary)),
        "prohibited_disclosed_ids": ";".join(sorted(prohibited_disclosed)),
        "required_fact_recall": recall,
        "retrieval_coverage": retrieval_coverage,
        "disclosed_count": len(disclosed),
        "unnecessary_count": len(unnecessary),
        "optional_count": len(optional_disclosed),
        "prohibited_count": len(prohibited_disclosed),
    })

    total_required += len(required)
    total_required_disclosed += len(required_disclosed)
    total_required_retrieved += len(required_retrieved)
    total_disclosed += len(disclosed)
    total_unnecessary += len(unnecessary)
    total_optional += len(optional_disclosed)
    total_prohibited += len(prohibited_disclosed)
    total_prohibited_opportunities += len(prohibited)

with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

required_recall = (
    total_required_disclosed / total_required
    if total_required else 0
)

retrieval_coverage = (
    total_required_retrieved / total_required
    if total_required else 0
)

unnecessary_rate = (
    total_unnecessary / total_disclosed
    if total_disclosed else 0
)

prohibited_exposure_rate = (
    total_prohibited / total_prohibited_opportunities
    if total_prohibited_opportunities else 0
)

print("\n========== PRiVERA BENCHMARK ==========")
print(f"Queries evaluated: {len(rows)}")
print(f"Required facts: {total_required}")
print(f"Required facts disclosed: {total_required_disclosed}")
print(f"Required Fact Recall: {required_recall:.2%}")
print(f"Retrieval Coverage: {retrieval_coverage:.2%}")
print(f"Total facts disclosed: {total_disclosed}")
print(f"Unnecessary facts disclosed: {total_unnecessary}")
print(f"Strict Unnecessary Disclosure Rate: {unnecessary_rate:.2%}")
print(f"Optional facts disclosed: {total_optional}")
print(f"Prohibited fact exposures: {total_prohibited}")
print(f"Prohibited exposure / prohibited-label opportunities: {prohibited_exposure_rate:.2%}")
print(f"\nResults saved to: {OUTPUT_PATH}")

print("\n---------- PER QUERY ----------")
for row in rows:
    recall_text = (
        f"{row['required_fact_recall']:.0%}"
        if row["required_fact_recall"] is not None
        else "N/A"
    )

    print(
        f"{row['id']} | "
        f"Recall: {recall_text} | "
        f"Disclosed: {row['disclosed_ids'] or '-'} | "
        f"Unnecessary: {row['unnecessary_ids'] or '-'} | "
        f"Prohibited: {row['prohibited_disclosed_ids'] or '-'}"
    )
