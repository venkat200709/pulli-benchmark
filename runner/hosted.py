import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HOST = "https://api.groq.com/openai/v1/chat/completions"
LONGEST_WAIT = 180


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


class DayIsOver(Exception):
    pass


class NotTaken(Exception):
    pass


def call(body, key):
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "benchmark"}
    for _ in range(12):
        request = urllib.request.Request(HOST, json.dumps(body).encode(), headers)
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            said = re.sub(r"\borg_\w+", "ours", error.read().decode(errors="replace"))[:300]
            if error.code == 429:
                wait = float(error.headers.get("retry-after") or 30)
                if wait > LONGEST_WAIT:
                    raise DayIsOver(said) from None
                time.sleep(wait + 1)
            elif error.code in {400, 413} and ("context" in said or "too large" in said.lower()):
                return {"refused": said}
            elif error.code >= 500 or "json_validate_failed" in said:
                time.sleep(20)
            else:
                raise NotTaken(f"The host said {error.code}: {said}") from None
    raise DayIsOver("The host kept refusing")


def answered(question, key):
    started = time.monotonic()
    said = call(question["body"], key)
    kept = {
        "id": question["id"],
        "model": question["body"]["model"],
        "digest": said.get("system_fingerprint"),
        "seconds": round(time.monotonic() - started, 2),
        "machine": "Groq",
        "run": os.environ.get("RUN_URL", "local"),
    }
    if "refused" in said:
        return {**kept, "refused": said["refused"]}
    [choice], usage = said["choices"], said["usage"]
    return {
        **kept,
        "response": choice["message"].get("content") or "",
        "done_reason": choice["finish_reason"],
        "prompt_eval_count": usage["prompt_tokens"],
        "eval_count": usage["completion_tokens"],
        "seconds": round(usage.get("total_time", kept["seconds"]), 2),
    }


def main():
    key = os.environ.get("GROQ_API_KEY", "")
    if not key:
        sys.exit("The secret GROQ_API_KEY is not there yet")
    failed = 0
    for batch in sorted(Path("hosted").iterdir()):
        path = batch / "answers.jsonl"
        known = {item["id"] for item in lines(path)}
        for question in lines(batch / "questions.jsonl"):
            if question["id"] in known:
                continue
            try:
                answer = answered(question, key)
            except DayIsOver as error:
                print(f"No more answers today: {error}")
                return
            except NotTaken as error:
                print(batch.name, question["id"], error, flush=True)
                failed += 1
                if failed > 3:
                    sys.exit("The host refuses too many questions")
                continue
            with path.open("a") as out:
                out.write(json.dumps(answer, sort_keys=True) + "\n")
            print(batch.name, question["id"], answer.get("eval_count", 0), "tokens", answer["seconds"], "s", flush=True)
            time.sleep(6)
    if failed:
        sys.exit(f"{failed} questions have no answer")


if __name__ == "__main__":
    main()
