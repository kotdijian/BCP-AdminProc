"""Normalize retrieval and editorial review logs. Preserve initial source IDs."""

from collect452 import *
from collect452_search import requests
from collections import Counter, defaultdict

A = D / "recheck_452"
A.mkdir(exist_ok=True)


def index():
    q, h = search_log()
    expected = {(x["uid"] + "-" + x["field"]): x["q"] for x in requests()}
    assert (
        len(q) == len(expected) and {x["query_id"]: x["query"] for x in q} == expected
    )
    rows = records()
    for x in (
        json.loads((C / "alternative.json").read_text())
        if (C / "alternative.json").exists()
        else []
    ):
        uid = x["key"][:5]
        parent = next(
            z
            for z in rows
            if z["url"] == x["url"] and z["uid"] == uid and z["route"] != "再試行"
        )
        row = dict.fromkeys(parent, "")
        row.update(
            uid=uid,
            key=uid + ("_web" if x["key"] == "23203_7a9f" else "_web" + x["key"][6:]),
            route="検索サービス",
            url=x["url"],
            parent=parent["key"],
            attempted_at=x["t"],
            result=x["status"],
        )
        rows.append(row)
    byurl = {
        (r["uid"], r["url"]): r["key"]
        for r in rows
        if r["route"] not in ["再試行", "検索サービス"]
    }
    for x in h:
        x["fetch_key"] = byurl.get((x["uid"], urldefrag(x["url"])[0]), "")
    for r in rows:
        key = r["key"]
        pages = sorted(C.glob(key + ".p*.ocr"))
        r["ocr_pages"] = " ".join(p.name.split(".")[-2][1:] for p in pages)
        p = C / (key + ".txt")
        txt = p.read_text() if p.exists() else ""
        txt += "".join(y.read_text() for y in pages)
        r["terms"] = " ".join(
            sorted(
                set(
                    re.findall(
                        "埋蔵文化財|包蔵地|遺跡地図|遺跡分布図|遺跡の有無|有無照会|埋文",
                        re.sub(r"\s", "", txt),
                    )
                )
            )
        )
        for field in ("anchor", "title"):
            t = r[field].strip()
            r[field] = "'" + t if t.startswith(("=", "+", "-", "@")) else t
    save(A / "queries.csv", sorted(q, key=lambda x: x["query_id"]))
    save(A / "results.csv", sorted(h, key=lambda x: (x["query_id"], x["rank"])))
    save(A / "fetches.csv", sorted(rows, key=lambda x: x["key"]))
    print(len(q), len(h), len(rows))


def report():
    rows = read(A / "fetches.csv")
    queries = read(A / "queries.csv")
    hits = read(A / "results.csv")
    review = {r["uid"]: r for r in json.loads((A / "reviewed.json").read_text())}
    targets = read(C / "targets.csv")
    assert set(review) <= set(r["uid"] for r in targets)
    log = []
    for r in targets:
        u = r["uid"]
        a = [x for x in rows if x["uid"] == u]
        orig = next((x for x in a if x["route"] == "登録"), None)
        assert bool(orig) == bool(r["url"])
        init = orig["result"] if orig else "登録URLなし"
        last = next(
            (
                x["result"]
                for x in a
                if orig and x["parent"] == orig["key"] and x["route"] == "再試行"
            ),
            init,
        )
        usable = [
            x
            for x in a
            if (x["result"] in ["HTML", "PDF"] and int(x["chars"]) >= 80)
            or x["ocr_pages"]
        ]
        match = [x for x in usable if x["terms"]]
        qs = [x for x in queries if x["uid"] == u]
        hh = [x for x in hits if x["uid"] == u]
        if u in review:
            reason = ""
        elif match:
            reason = "関連語あり・確認方法や手続に関する採録箇所を確定できず"
        elif usable:
            reason = "取得したテキストの範囲で対象語未検出"
        elif not a:
            reason = "取得対象となる自治体資料を検索結果から特定できず"
        elif any(x["http"] == "200" and x["curl_exit"] == "0" for x in a):
            reason = "取得した本文が短い・判読不能または対象外形式"
        else:
            reason = "直接取得失敗・採録可能な代替本文未確保"
        failures = [
            x
            for x in a
            if x["result"] not in ["HTML", "PDF", "検索サービス本文取得"]
            and not x["ocr_pages"]
        ]
        todo = (
            ""
            if not reason
            else (
                "候補の原本・掲載元を再確認"
                if match
                else (
                    "取得失敗・短文・別形式を確認"
                    if failures or not usable and a
                    else "別の公式資料を探索"
                )
            )
        )
        chosen = review.get(u, {})
        log.append(
            dict(
                uid=u,
                prefecture=r["pref"],
                municipality=r["name"],
                original_url=r["url"],
                original_first=init,
                original_last=last,
                queries=len(qs),
                hits=len(hh),
                attempts=len(a),
                usable=len(usable),
                term_hits=len(match),
                failed_or_other=len(failures),
                ocr_pages=sum(len(x["ocr_pages"].split()) for x in a),
                selected_key=chosen.get("key", ""),
                topic=chosen.get("topic", ""),
                not_collected_reason=reason,
                next_check=todo,
            )
        )
    for field in ("original_first", "original_last", "not_collected_reason"):
        print(field, Counter(x[field] for x in log))
    print("OCR", sum(x["ocr_pages"] for x in log))

    return log


if __name__ == "__main__":
    if sys.argv[1] == "index":
        index()
    if sys.argv[1] == "report":
        save(C / "draft_summary.csv", report())
