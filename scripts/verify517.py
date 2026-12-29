"""Compare the current batch with a clean input directory (full or relevant files)."""
import csv
import json
import sys
from pathlib import Path

base = Path(sys.argv[1])
batch = sys.argv[2]
D = Path("SourceMetadata")
B = D / "recheck_517" / batch


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def rows(p):
    with p.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def index(a, k="uid"):
    result = {r[k]: r for r in a}
    assert len(a) == len(result)
    return result


plan = read(B / "plan.json")
uids = set(plan["queries"])
logs = {u: read(B / (u+".json")) for u in uids}
for p in [Path("TASKS.csv"), D/"observations.csv", D/"sources.csv", D/"source_roles.csv"]:
    old, new = rows(base/p), rows(p)
    assert [r for r in old if r["uid"] not in uids] == [r for r in new if r["uid"] not in uids]
    if p.name in ("sources.csv", "source_roles.csv"):
        from collections import Counter
        assert not (Counter(tuple(r.items()) for r in old) - Counter(tuple(r.items()) for r in new))
        continue
    a, b = index(old), index(new)
    assert a.keys() == b.keys()
    allowed = {"status","batch_id","updated_on","outcome","evidence","next_step"} if p.name=="TASKS.csv" else {
        "checked_on","change_flag","change_description","additional_check_source_id"}
    for u in uids:
        assert all(a[u][k] == b[u][k] for k in a[u] if k not in allowed)
    if p.name == "TASKS.csv":
        tasks = b
        assert len(b) == 517
    else:
        obs = b
src = index(rows(D/"sources.csv"), "source_id")
roles = rows(D/"source_roles.csv")
for r in roles:
    assert src[r["source_id"]]["uid"] == r["uid"]
found = set()
n = 0
for prefix in {u[:2] for u in uids}:
    p, = Path("TextExamples").glob(prefix+"_*.json")
    x, y = read(base/p), read(p)
    a, b = [index(doc.pop("municipalities"), "municipality_code") for doc in (x,y)]
    assert x == y and a.keys() == b.keys()
    for u in a:
        if u not in uids:
            assert a[u] == b[u]
            continue
        assert all(a[u][k]==b[u][k] for k in a[u] if k not in ("source_catalog","paragraphs","retrieved_date"))
        t, r = tasks[u], logs[u]
        assert t["batch_id"] == batch and t["status"] == "done" and r["uid"] == u
        assert read(Path(t["evidence"])) == r
        found.add(u)
        quotes = [z for z in b[u]["paragraphs"] if z["kind"]=="excerpt" and z["text"].strip()]
        if not quotes:
            assert t["outcome"]=="no_excerpt" and not r["decision"].get("rank")
            continue
        n += len(quotes)
        assert t["outcome"]=="collected" and [z["text"] for z in quotes]==[r["decision"]["quote"]]
        sid = obs[u]["additional_check_source_id"]
        url = src[sid]["url"]
        assert src[sid]["uid"] == u and url == b[u]["source_catalog"]["additional_check_url"]
        assert url == (r["prior"]["url"] if r["decision"]["rank"] == -1 else r["decision"].get("linked_url",r["hits"][r["decision"]["rank"]-1]["url"])) == quotes[0]["links"][0]["url"]
        assert sum(z["source_id"]==sid and z["source_role"]=="additional_check" for z in roles)==1
assert found == uids
print("checked",len(found),"collected",sum(tasks[u]["outcome"]=="collected" for u in found),"excerpts",n)
