import json
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine import run_privera
TEST_PATH = ROOT / "evaluation" / "test_queries.json"
RESULT_PATH = ROOT / "evaluation" / "results.csv"


def main():
    with TEST_PATH.open("r", encoding="utf-8") as file:
        tests = json.load(file)

    results = []

    for test in tests:
        output = run_privera(test["query"])

        selected_categories = sorted({
            item["category"] for item in output["disclosed"]
        })

        expected_categories = sorted(test["expected_categories"])

        if expected_categories:
            matched = set(selected_categories) == set(expected_categories)
            status = "PASS" if matched else "FAIL"
        else:
            matched = len(selected_categories) == 0
            status = "PASS" if matched else "FAIL"

        results.append({
            "id": test["id"],
            "query": test["query"],
            "type": test["type"],
            "expected_categories": ", ".join(expected_categories),
            "selected_categories": ", ".join(selected_categories),
            "retrieved_count": len(output["candidates"]),
            "disclosed_count": len(output["disclosed"]),
            "withheld_count": len(output["withheld"]),
            "status": status
        })

    with RESULT_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    passed = sum(result["status"] == "PASS" for result in results)
    total = len(results)

    print("\n--- PRiVERA Evaluation ---\n")

    for result in results:
        print(f'{result["id"]}: {result["status"]}')
        print(f'  Query: {result["query"]}')
        print(f'  Expected: {result["expected_categories"] or "NONE"}')
        print(f'  Selected: {result["selected_categories"] or "NONE"}')
        print()

    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")
    print(f"Results saved to: {RESULT_PATH}")


if __name__ == "__main__":
    main()
