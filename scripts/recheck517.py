"""Run from repository root. Use a clean checkout of plan.base for replay."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

parser = argparse.ArgumentParser()
parser.add_argument("action", choices=["plan", "queue", "record", "apply"])
parser.add_argument("batch")
parser.add_argument("--group", default="A1")
parser.add_argument("--limit", type=int, default=10)
parser.add_argument("--base")
args = parser.parse_args()
D = Path("SourceMetadata")
assert re.fullmatch(r"[A-Za-z0-9_-]+", args.batch)
B = D / "recheck_517" / args.batch
T = Path("TASKS.csv")


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def unique(rows, key="uid"):
    index = {r[key]: r for r in rows}
    assert len(index) == len(rows)
    return index


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def save(path, rows):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


tasks = unique(read(T))
assert len(tasks) == 517 and all(re.fullmatch("[0-9]{5}", u) for u in tasks)
plan = B / "plan.json"
if args.action == "plan":
    assert args.base and re.fullmatch("[0-9a-f]{40}", args.base) and args.limit > 0
    ids = [u for u, t in sorted(tasks.items()) if t["group"] == args.group
           and t["assignee"] == "agent" and t["status"] == "pending"][:args.limit]
    assert ids
    queries = {}
    for u in ids:
        t = tasks[u]
        host = urlsplit(t["reference"]).hostname
        prefix = "site:" + host if host else t["prefecture"]
        queries[u] = prefix + " " + t["municipality"] + ' "埋蔵文化財" (開発 OR 工事 OR 照会 OR 事前協議 OR 要綱)'
    B.mkdir(parents=True, exist_ok=False)
    plan.write_text(dump(dict(batch_id=args.batch, base=args.base, group=args.group,
        scope="公式ドメインの案内・開発手続・例規を横断。旧PDF除外。各1式、上位5件以内、関連する新規候補の本文を各2件まで確認。検索結果だけで採録しない。",
        queries=queries)), encoding="utf-8")
    sys.exit()

p = json.loads(plan.read_text(encoding="utf-8"))
assert p["batch_id"] == args.batch
Q = p["queries"]
for u in Q:
    t = tasks[u]
    assert t["group"] == p["group"] and t["assignee"] == "agent"
    assert t["status"] == "pending" or t["batch_id"] == args.batch


def check(r):
    u = r["uid"]
    assert Q[u] == r["query"] and r["time"] and r["service"]
    assert r["status"] in ("zero", "ok", "error")
    routes = p["group"] in ("A4","A5")
    manual = p["group"] in ("M1","M2")
    a3 = routes or p["group"] == "A3"
    if manual:
        assert r["direct"]["url"]==p["references"][u]==r["prior"]["url"]
        assert r["review"] and r["direct"]["time"] and r["prior"]["time"]
        assert len(set(v["rank"] for v in r["views"]))==len(r["views"])
        extra=p.get("additional",{}).get("queries",{}).get(u)
        if extra:
            e=r["extra"]
            assert extra==e["query"] and e["time"] and e["count"]==len(e["hits"])<=5
            assert e["status"]==("ok" if e["count"] else "zero")
            assert all(h["rank"]==i and h["title"] and h["reason"] for i,h in enumerate(e["hits"],1))
            assert len(r["views"])+sum("view" in h for h in e["hits"])<=5
    if routes:
        assert [v["url"] for v in r["routes"] if v["depth"] is None] == p["retry"][u]
        assert [v["url"] for v in r["routes"] if v["depth"]==0] == [p["tops"][u]]
        for i,url in enumerate(p["retry"][u]):
            assert r["navigation"]["r"+str(i)]["url"]==url
        q=p.get("supplement",{}).get("queries",{}).get(u)
        if q:
            e=r["extra"]
            assert e["query"]==q and e["time"] and e["count"]==len(e["hits"])<=5
            assert e["status"]==("ok" if e["count"] else "zero")
            assert all(h["rank"]==i and h["reason"] for i,h in enumerate(e["hits"],1))
    if a3 or manual:
        assert len(r["searches"]) == len(Q[u]) == (2 if manual else 4)
        assert [x["query"] for x in r["searches"]] == Q[u]
        for i,x in enumerate(r["searches"],1):
            assert x["status"] == ("ok" if x["count"] else "zero")
            assert x["count"] <= 5 and x["time"]
            assert [h["position"] for h in r["hits"] if h["search"]==i]==list(range(1,x["count"]+1))
        assert r["count"] == sum(x["count"] for x in r["searches"])
    assert r["count"] == len(r["hits"]) <= (10 if manual else 20 if a3 else 5)
    assert (r["status"] == "ok") == bool(r["count"])
    for i, h in enumerate(r["hits"], 1):
        assert i == h["rank"] and h["url"].startswith(("https://", "http://"))
        assert h["reason"] and h["title"]
    assert len({v["rank"] for v in r["views"]}) <= (5 if manual else 4 if routes else 3 if a3 else 2)
    for v in r["views"]:
        assert 1 <= v["rank"] <= r["count"] and v["status"] in ("ok", "error")
    d = r["decision"]
    assert d["note"]
    if d.get("rank"):
        assert d["quote"].strip() and d["title"]
        if d["rank"] == -1:
            if a3:
                assert any(x.get("fetch")==r["prior"] for x in r["links"]["candidates"])
            else:
                assert p["references"][u] == r["prior"]["url"]
            assert r["prior"]["status"]=="ok"
            return
        if d.get("linked_url"):
            assert r["supplement"]["url"] == d["linked_url"]
            assert r["supplement"]["status"] == "ok" and r["supplement"]["rank"] == d["rank"]
        assert 1 <= d["rank"] <= r["count"]
        assert any(v["rank"] == d["rank"] and v["status"] == "ok" for v in r["views"])


if args.action == "record":
    for line in sys.stdin:
        r = json.loads(line)
        check(r)
        dest = B / (r["uid"] + ".json")
        if dest.exists():
            assert json.loads(dest.read_text(encoding="utf-8")) == r, dest
        else:
            tmp = dest.with_suffix(".tmp")
            tmp.write_text(dump(r), encoding="utf-8")
            tmp.replace(dest)
    sys.exit()

logs = {}
for u, q in Q.items():
    path = B / (u + ".json")
    if path.exists():
        r = json.loads(path.read_text(encoding="utf-8"))
        assert u == r["uid"]
        check(r)
        logs[u] = r
    elif args.action == "queue":
        print(json.dumps(dict(uid=u, query=q), ensure_ascii=False))
if args.action == "queue":
    sys.exit()
assert logs.keys() == Q.keys()
if all(tasks[u]["status"] == "done" for u in Q):
    sys.exit("Already applied. Use a clean base for replay.")
assert all(tasks[u]["status"] == "pending" for u in Q)
sources = read(D / "sources.csv")
roles = read(D / "source_roles.csv")
obs = unique(read(D / "observations.csv"))
by_id = unique(sources, "source_id")
docs, muni = {}, {}
for prefix in sorted({u[:2] for u in Q}):
    path, = Path("TextExamples").glob(prefix + "_*.json")
    doc = json.loads(path.read_text(encoding="utf-8"))
    docs[path] = doc
    assert len(doc["municipalities"]) == doc["municipality_count"]
    muni.update(unique(doc["municipalities"], "municipality_code"))
for u, r in logs.items():
    t, m, o = tasks[u], muni[u], obs[u]
    assert t["municipality"] == m["municipality_name"]
    assert not any(x["kind"] == "excerpt" and x["text"].strip() for x in m["paragraphs"])
    assert r["status"] != "error", "Resolve search errors before applying"
    d = r["decision"]
    note = d["note"]
    day = r["time"][:10]
    cat = m["source_catalog"]
    state = "個別精査・未収録" if p["group"] in ("M1","M2") else "再検索・未収録"
    if d.get("rank"):
        rank = d["rank"]
        url = r["prior"]["url"] if rank == -1 else r["hits"][rank-1]["url"]
        date = r["prior"]["time"][:10] if rank == -1 else next(v["time"][:10] for v in r["views"] if v["rank"] == rank and v["status"] == "ok")
        if d.get("linked_url"):
            url = d["linked_url"]
            date = r["supplement"]["time"][:10]
        assert not cat["additional_check_url"] and not o["additional_check_source_id"]
        pool = [s for s in sources if s["uid"] == u]
        sid = next((s["source_id"] for s in pool if s["url"] == url), None)
        if not sid:
            serial = max([int(s["source_id"].split("-S")[1]) for s in pool]+[0])+1
            sid = f"{u}-S{serial:04d}"
            assert sid not in by_id
            by_id[sid] = dict(uid=u, source_id=sid, url=url)
            sources.append(by_id[sid])
        state = "再検索・原文収録" if p["group"] in ("A3","A4","A5") else "再検索・原文収録（対象限定）"
        if p["group"] in ("M1","M2"):
            state = "個別精査・原文収録"
        o["additional_check_source_id"] = sid
        cat["additional_check_url"] = url
        m["retrieved_date"] = date
        title = d["title"]
        label = "PDF" if ".pdf" in url.lower() else "ウェブ資料"
        m["paragraphs"] = [
            dict(kind="source_title", text=title, links=[dict(text=title, url=url)]),
            dict(kind="source_type", text=label),
            dict(kind="excerpt", text=d["quote"], links=[dict(text=label, url=url)]),
            dict(kind="note", text=note)]
        roles.append(dict(uid=u, source_id=sid, source_role="additional_check",
            source_title=title, verification_status=state, checked_on=day,
            legacy_table="", legacy_row="", change_flag="1",
            change_description=args.batch+" "+note, acquisition_method="automatic",
            acquisition_date=date))
    cat["source_status"] = state
    o.update(checked_on=day, change_flag="1", change_description=(
        o["change_description"]+" "+args.batch+" "+state+"。"+note).strip())
    t.update(status="done", batch_id=args.batch, updated_on=day,
             outcome="collected" if d.get("rank") else "no_excerpt",
             evidence=str(B / (u+".json")),
             next_step="適用範囲を保って後日判定" if d.get("rank") else d.get("next_step","別語・別ドメインの探索候補"))
for row in roles:
    assert by_id[row["source_id"]]["uid"] == row["uid"]
for u in Q:
    for key in ("primary_source_id", "collected_source_id", "additional_check_source_id"):
        if obs[u][key]:
            assert by_id[obs[u][key]]["uid"] == u
for path, doc in docs.items():
    path.write_text(dump(doc), encoding="utf-8")
save(D / "sources.csv", sorted(sources, key=lambda s: s["uid"]))
save(D / "source_roles.csv", sorted(roles, key=lambda s: s["uid"]))
save(D / "observations.csv", list(obs.values()))
save(T, list(tasks.values()))
