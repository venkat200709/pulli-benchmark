import json
import sys
from math import ceil
from pathlib import Path

MINUTES_A_JOB = 30
MOST_JOBS = 200


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def main(names):
    jobs = []
    for batch in sorted(Path("batches").iterdir()):
        known = {item["id"] for item in lines(batch / "answers.jsonl")}
        open_ones = [item for item in lines(batch / "questions.jsonl") if item["id"] not in known]
        if not open_ones or (names and batch.name not in names):
            continue
        minutes = sum(item["expected_seconds"] for item in open_ones) / 60
        count = max(min(18, len(open_ones)), ceil(minutes / MINUTES_A_JOB))
        models = " ".join(sorted({item["body"]["model"] for item in open_ones}))
        jobs += [{"batch": batch.name, "shard": index, "of": count, "models": models} for index in range(count)]
    print(f"jobs={json.dumps(jobs[:MOST_JOBS])}")
    print(f"any={'true' if jobs else 'false'}")


if __name__ == "__main__":
    main(sys.argv[1:])
