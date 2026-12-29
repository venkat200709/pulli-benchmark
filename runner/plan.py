import json
import sys
from pathlib import Path


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def main(most):
    jobs = []
    for batch in sorted(Path("batches").iterdir()):
        known = {item["id"] for item in lines(batch / "answers.jsonl")}
        open_ones = [item for item in lines(batch / "questions.jsonl") if item["id"] not in known]
        if not open_ones:
            continue
        minutes = sum(item["expected_seconds"] for item in open_ones) / 60
        count = max(1, min(most, len(open_ones), round(minutes / 8 + 0.5)))
        models = " ".join(sorted({item["body"]["model"] for item in open_ones}))
        jobs += [{"batch": batch.name, "shard": index, "of": count, "models": models} for index in range(count)]
    print(f"jobs={json.dumps(jobs[:most])}")
    print(f"any={'true' if jobs else 'false'}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
