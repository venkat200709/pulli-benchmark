import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROUNDS = 16


def prompts(pulli, group):
    code = "import sys\nfrom pulli.benchmark.cases import cases\nfrom pathlib import Path\n"
    code += "print('\\n'.join(case.id for case in cases(Path('../../benchmark')) if case.group in sys.argv[1:] or not sys.argv[1:]))"
    said = subprocess.run(["uv", "run", "--locked", "python", "-c", code, *([group] if group else [])], cwd=pulli, check=True, capture_output=True, text=True)
    return sorted(said.stdout.split(), key=lambda name: hashlib.sha256(name.encode()).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pulli", type=Path)
    parser.add_argument("--half", required=True)
    parser.add_argument("--shard", type=int, required=True)
    parser.add_argument("--of", type=int, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--group", default="")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--minutes", type=float, default=320)
    given = parser.parse_args()
    pulli, out, started = given.pulli.resolve() / "apps/api", given.out.resolve(), time.monotonic()
    work, batches = out / "work", HERE / "batches"
    mine = prompts(pulli, given.group)[given.shard :: given.of]
    print(f"{len(mine)} prompts", flush=True)
    for number in range(1, ROUNDS + 1):
        batch = f"{given.name}-{given.half}-{number:02}-{given.shard:02}"
        subprocess.run(
            ["uv", "run", "--locked", "python", "-m", "pulli.benchmark", "advance", "--work", str(work)]
            + ["--batches", str(batches), "--batch", batch, "--half", given.half, "--only", ",".join(mine)],
            cwd=pulli,
            check=True,
        )
        left = given.minutes - (time.monotonic() - started) / 60
        if not (batches / batch).exists() or left < 5:
            break
        subprocess.run(
            [sys.executable, "runner/answer.py", f"batches/{batch}", "--out", str(out / "part.jsonl"), "--minutes", str(left)],
            cwd=HERE,
            check=True,
        )
        shutil.move(out / "part.jsonl", batches / batch / "answers.jsonl")
        shutil.copytree(batches / batch, out / "batches" / batch)
    for place in work.glob("*/records"):
        with tarfile.open(out / f"{given.name}.{place.parent.name}.{given.half}-{given.shard:02}.tar.gz", "w:gz") as kept:
            kept.add(place, arcname="records")
            if (place.parent / "journals").exists():
                kept.add(place.parent / "journals", arcname="journals")
    shutil.rmtree(work)
    print(json.dumps({"minutes": round((time.monotonic() - started) / 60, 1)}))


def gather(home):
    merged = {}
    for part in sorted(home.glob("*/batches/*")):
        batch, _ = part.name.rsplit("-", 1)
        for name in ("questions.jsonl", "answers.jsonl"):
            lines = (part / name).read_text().splitlines() if (part / name).exists() else []
            merged.setdefault((batch, name), {}).update({json.loads(line)["id"]: line for line in lines})
    for (batch, name), found in merged.items():
        place = HERE / "batches" / batch / name
        place.parent.mkdir(exist_ok=True)
        place.write_text("".join(found[key] + "\n" for key in sorted(found)))
    for part in home.glob("*/*.tar.gz"):
        place = HERE / "whole" / part.name
        place.parent.mkdir(exist_ok=True)
        shutil.copy(part, place)


def plan(path):
    asked = json.loads(path.read_text())
    jobs = [{"half": half, "shard": at, "of": count} for half, count in asked["halves"].items() for at in asked.get("shards", range(count))]
    print(f"jobs={json.dumps(jobs)}\npulli={asked['pulli']}\nname={asked['name']}\ngroup={asked.get('group', '')}")


if __name__ == "__main__":
    command = sys.argv.pop(1)
    if command == "measure":
        main()
    else:
        {"gather": gather, "plan": plan}[command](Path(sys.argv[1]))
