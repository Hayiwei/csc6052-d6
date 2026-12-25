import csv
from collections import defaultdict

from run import CONFIG, ROOT, TASKS

TASK = {t["id"]: t for t in TASKS}


def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def score(row):
    task = TASK[row["task"]]
    if task["issue"]:
        return {"clarified": int(row["conflict_ok"])}
    low, high = (task["targets"] | task["invariants"])["length"]
    ok = {"length": int(low <= int(row["words"]) <= high), "format": int(row["format"])}
    joint = ok["length"] * ok["format"]
    if not row["fact_1_ok"]:
        return {"joint": joint}
    count = sum(int(row[f"fact_{i}_ok"]) for i in (1, 2, 3))
    ok.update(tone=int(row["tone_ok"]), reading=int(row["reading_ok"]),
              language=int(row["english_ok"]), facts=int(count == 3 and row["no_additions"] == "1"))
    targets = sum(ok[k] for k in task["targets"])
    changes = sum(1 - ok[k] for k in task["invariants"])
    return dict(targets=targets, strict=int(targets == len(task["targets"])), joint=joint,
                changes=changes, any_change=int(changes > 0), retained=count, faithful=ok["facts"],
                both=joint * ok["facts"], all_rules=int(all(ok.values())))


def main():
    first, follow, audits = defaultdict(list), defaultdict(list), defaultdict(list)
    controls, repeats = {}, defaultdict(list)
    for row in read("scores.csv"):
        tid, prompt = row["task"], row["prompt"]
        task = TASK[tid]
        result = score(row)
        if task["split"] == "test":
            if "joint" in result:
                repeats[tid, prompt].append(result["joint"])
            if int(row["seed"]) != CONFIG["seeds"][0]:
                continue
            first[prompt].append(result)
            if prompt == "A" and "joint" in result:
                controls[tid] = result["joint"]
        else:
            for key in (task["direction"], "total"):
                follow[key, prompt].append(result["joint"])
        if "faithful" in result:
            audits[task["split"]].append(result)

    print(f"{'Table 1':14} {'A':>7} {'B':>7} {'C':>7}")
    for field in ("targets", "strict", "joint", "changes", "any_change", "retained", "faithful", "clarified"):
        cells = []
        for prompt in "ABC":
            vals = [r[field] for r in first[prompt] if field in r]
            units = 3 if field in ("targets", "changes", "retained") else 1
            cells.append(f"{sum(vals)}/{len(vals) * units}")
        print(f"{field:14}", *(f"{value:>7}" for value in cells))

    print("\nTable 2             N   Joint   Faithful    Both   All rules")
    for split in ("test", "extension"):
        sample = audits[split]
        totals = [sum(r[k] for r in sample) for k in ("joint", "faithful", "both", "all_rules")]
        print(f"{split:14} {len(sample):6} {totals[0]:7} {totals[1]:10} {totals[2]:7} {totals[3]:11}")

    print("\nTable 3              A       B       C   Total")
    for key in ("shorten", "preserve", "expand", "total"):
        values = [follow[key, p] for p in "ABC"]
        n, passed = sum(map(len, values)), sum(map(sum, values))
        print(f"{key:14}", *(f"{sum(v):>7}" for v in values), f"  {passed}/{n} ({passed / n:.1%})")

    shared = [r for r in read("classmates.csv") if r["kind"] == "rewrite"]
    passes = sum(int(r["length_and_format"]) for r in shared)
    count = sum(int(r["submitted"]) for r in shared)
    direct = sum(controls[r["task"]] for r in shared)
    panel = [x for x in repeats.values() if len(x) == 3]
    print(f"\nParticipants {passes}/{count}, prompt A {direct}/{len(shared)}")
    print(f"Stable across three seeds: {sum(len(set(x)) == 1 for x in panel)}/{len(panel)}")


if __name__ == "__main__":
    main()
