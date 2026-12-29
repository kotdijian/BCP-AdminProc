"""Check reviewed data against the input Git revision (not against live websites)."""

from collect452 import *
from collect452_search import requests
from collections import Counter
import io

BASE = "9108f492a809e5ab596ab71824dcd5975084fd39"
A = D / "recheck_452"


def original(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"]).decode()


def check():
    rows = read(A / "summary.csv")
    scope = {r["uid"] for r in rows}
    assert len(rows) == len(scope) == 452
    review = {e["uid"]: e for e in json.loads((A / "reviewed.json").read_text())}
    old = {
        r["uid"]: r
        for r in csv.DictReader(io.StringIO(original(D / "observations.csv")))
    }
    current = {r["uid"]: r for r in read(D / "observations.csv")}
    assert len(old) == len(current) == 1788
    assert {u for u in old if old[u] != current[u]} == scope
    changed = set()
    counts = Counter()
    for p in sorted(Path("TextExamples").glob("*.json")):
        before = json.loads(original(p))
        after = json.loads(p.read_text())
        mb = before.pop("municipalities")
        ma = after.pop("municipalities")
        assert before == after
        for b, a in zip(mb, ma, strict=True):
            u = b["municipality_code"]
            assert u == a["municipality_code"]
            if b != a:
                changed.add(u)
            excerpts = [
                r["text"]
                for r in a["paragraphs"]
                if r["kind"] == "excerpt" and r["text"].strip()
            ]
            counts[bool(excerpts)] += 1
            if u in scope:
                assert not any(
                    x["kind"] == "excerpt" and x["text"].strip()
                    for x in b["paragraphs"]
                )
                assert excerpts == review.get(u, {}).get("quotes", [])
    assert changed == scope
    assert (
        original("Analysis/classification.csv")
        == Path("Analysis/classification.csv").read_text()
    )
    for name in ["sources.csv", "source_roles.csv"]:
        prior = list(csv.DictReader(io.StringIO(original(D / name))))
        now = read(D / name)
        assert [x for x in prior if x["uid"] not in scope] == [
            x for x in now if x["uid"] not in scope
        ]
        assert not Counter(tuple(x.values()) for x in prior) - Counter(
            tuple(x.values()) for x in now
        )
    src = {x["source_id"]: x for x in read(D / "sources.csv")}
    fetch = {x["key"]: x for x in read(A / "fetches.csv")}
    queries = read(A / "queries.csv")
    hits = read(A / "results.csv")
    counts_by_q = Counter(x["query_id"] for x in hits)
    assert sum(int(x["returned"]) for x in queries) == len(hits)
    assert all(counts_by_q[x["query_id"]] == int(x["returned"]) for x in queries)
    assert len({(x["query_id"], x["rank"]) for x in hits}) == len(hits)
    for x in rows:
        u = x["uid"]
        if u not in review:
            assert x["not_collected_reason"] and not x["source_id"]
            continue
        f = fetch[x["selected_key"]]
        s = src[x["source_id"]]
        assert s["uid"] == f["uid"] == u and urldefrag(s["url"])[0] == f["url"]
        assert s["source_id"] in (
            current[u]["primary_source_id"],
            current[u]["additional_check_source_id"],
        )
        assert not x["not_collected_reason"]
    print("OK", len(scope), len(review), counts)


if __name__ == "__main__":
    check()
