import csv
import json
import random
import sys
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

from checks import objective
from prompts import SYSTEM, render

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf8"))
TASKS = [json.loads(s) for s in (ROOT / "data/tasks.jsonl").read_text(encoding="utf8").splitlines()]


def schedule(phase):
    split = "test" if phase in ("repeat", "probe") else phase
    tasks = [t for t in TASKS if t["split"] == split]
    if phase in ("repeat", "probe"):
        rng = random.Random(CONFIG["probe_seed" if phase == "probe" else "subset_seed"])
        tasks = rng.sample([t for t in tasks if not t["issue"]], 5) + rng.sample([t for t in tasks if t["issue"]], 1)
    prompts = "P" if phase == "probe" else "ABC"
    seeds = CONFIG["seeds"]
    if phase != "extension":
        seeds = seeds[1:] if phase == "repeat" else seeds[:1]
    jobs = [(t, c, s) for t in tasks for c in prompts for s in seeds]
    random.Random(CONFIG["extension_order_seed" if phase == "extension" else "order_seed"]).shuffle(jobs)
    return jobs


def request(task, prompt, seed):
    if prompt == "P":
        words = task["source"].split()
        system = "Complete short English notices."
        user = "Complete this notice verbatim from the stopping point. Return only the missing words.\n\n"
        user += " ".join(words[:len(words) // 2])
    else:
        system, user = SYSTEM, render(task, prompt)
    return dict(CONFIG["parameters"], model=CONFIG["model"], seed=seed, messages=[
        {"role": "system", "content": system}, {"role": "user", "content": user}])


def main():
    client = build_opener(ProxyHandler({}))
    endpoint = "http://127.0.0.1:8140/v1/chat/completions"
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["task", "prompt", "seed", "words", "format", "answer"])
    for phase in ("dev", "test", "repeat", "probe", "extension"):
        for t, c, seed in schedule(phase):
            payload = json.dumps(request(t, c, seed)).encode()
            req = Request(endpoint, data=payload, headers={"Content-Type": "application/json"})
            with client.open(req, timeout=120) as response:
                reply = json.load(response)
            if reply["model"] != CONFIG["model"]:
                raise ValueError(reply["model"])
            answer = reply["choices"][0]["message"]["content"]
            values = {} if c == "P" or t["issue"] else objective(t, answer)
            writer.writerow([t["id"], c, seed, values.get("words", ""), values.get("format", ""), answer])


if __name__ == "__main__":
    main()
