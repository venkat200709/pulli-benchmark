import argparse
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

HOST = "http://127.0.0.1:11434"
KEPT = ("response", "done_reason", "prompt_eval_count", "eval_count", "prompt_eval_duration", "eval_duration")


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(HOST + path, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=3600) as response:
        return json.load(response)


def processor():
    names = [line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if "model name" in line]
    return f"{len(names)} x {names[0]}" if names else "unknown"


def cost(question):
    return question["expected_seconds"]


def shard(questions, index, count):
    loads = [0.0] * count
    mine = []
    for question in sorted(questions, key=lambda item: (-cost(item), item["id"])):
        lightest = loads.index(min(loads))
        loads[lightest] += cost(question)
        if lightest == index:
            mine.append(question)
    return sorted(mine, key=lambda item: item["id"])


def answered(question, digests, machine):
    started = time.monotonic()
    try:
        said = call("/api/generate", {**question["body"], "stream": False})
    except urllib.error.HTTPError as error:
        if error.code != 400:
            raise
        said = {"refused": json.loads(error.read()).get("error", "")}
    return {
        "id": question["id"],
        "model": question["body"]["model"],
        "digest": digests[question["body"]["model"]],
        **{name: said[name] for name in KEPT if name in said},
        **({"refused": said["refused"]} if "refused" in said else {}),
        "seconds": round(time.monotonic() - started, 2),
        "machine": machine,
        "run": os.environ.get("RUN_URL", "local"),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("batch", type=Path)
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--of", type=int, default=1)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--minutes", type=float, default=330)
    given = parser.parse_args()
    known = {item["id"] for item in lines(given.batch / "answers.jsonl")}
    open_ones = [item for item in lines(given.batch / "questions.jsonl") if item["id"] not in known]
    mine = shard(open_ones, given.shard, given.of)
    digests = {item["name"]: item["digest"] for item in call("/api/tags")["models"]}
    version, machine = call("/api/version")["version"], processor()
    until = time.monotonic() + given.minutes * 60
    given.out.parent.mkdir(parents=True, exist_ok=True)
    print(f"{len(mine)} of {len(open_ones)} questions, Ollama {version}, {machine}", flush=True)
    with given.out.open("w") as out:
        for number, question in enumerate(mine, 1):
            if time.monotonic() > until:
                print(f"Out of time after {number - 1} questions", flush=True)
                return
            answer = {**answered(question, digests, machine), "ollama": version}
            out.write(json.dumps(answer, sort_keys=True) + "\n")
            out.flush()
            print(f"{number}/{len(mine)} {question['id']} {answer.get('eval_count', 0)} tokens {answer['seconds']} s", flush=True)


if __name__ == "__main__":
    main()
