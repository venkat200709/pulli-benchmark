import json
import sys
from pathlib import Path


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def main(home):
    for batch in sorted(Path("batches").iterdir()):
        asked = {item["id"] for item in lines(batch / "questions.jsonl")}
        found = {item["id"]: item for item in lines(batch / "answers.jsonl")}
        for part in sorted(home.glob(f"{batch.name}-*.jsonl")):
            for item in lines(part):
                if item["id"] in asked:
                    found.setdefault(item["id"], item)
        if found:
            text = "".join(json.dumps(found[name], sort_keys=True) + "\n" for name in sorted(found))
            (batch / "answers.jsonl").write_text(text)
        print(f"{batch.name}: {len(found)} of {len(asked)} questions answered")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
