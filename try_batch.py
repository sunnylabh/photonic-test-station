from collections import Counter
from station import run_batch

results = run_batch()

counts = Counter(r["result"] for r in results)
print()
print("Summary:", dict(counts))
print(f"Yield: {100 * counts['PASS'] / len(results):.1f} %")