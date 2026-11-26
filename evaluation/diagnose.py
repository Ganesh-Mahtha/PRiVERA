import csv
from pathlib import Path

path = Path("evaluation/benchmark_results.csv")

with path.open("r", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

for row in rows:
    required = set(row["required_ids"].split(";")) if row["required_ids"] else set()
    disclosed = set(row["disclosed_ids"].split(";")) if row["disclosed_ids"] else set()
    retrieved = set(row["retrieved_ids"].split(";")) if row["retrieved_ids"] else set()

    missed = required - disclosed
    missed_retrieval = required - retrieved
    missed_filter = required & retrieved - disclosed

    print(f"\n{row['id']} [{row['scenario']}]")
    print(f"  Required:          {sorted(required) or '-'}")
    print(f"  Retrieved:         {sorted(retrieved) or '-'}")
    print(f"  Disclosed:         {sorted(disclosed) or '-'}")
    print(f"  Missed overall:    {sorted(missed) or '-'}")
    print(f"  Missed retrieval:  {sorted(missed_retrieval) or '-'}")
    print(f"  Missed filtering:  {sorted(missed_filter) or '-'}")
