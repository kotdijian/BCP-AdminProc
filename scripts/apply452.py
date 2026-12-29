"""Replay reviewed decisions from the pinned input checkout. Never reclassify."""

from audit452 import *


def apply():
    targets()
    summary = report()
    review = {r["uid"]: r for r in json.loads((A / "reviewed.json").read_text())}
    fetch = {r["key"]: r for r in read(A / "fetches.csv")}
    paths = sorted(Path("TextExamples").glob("*.json"))
    data = {p: json.loads(p.read_text()) for p in paths}
    mun = {
        x["municipality_code"]: x for d in data.values() for x in d["municipalities"]
    }
    obs = read(D / "observations.csv")
    ob = {x["uid"]: x for x in obs}
    roles = read(D / "source_roles.csv")
    sources = read(D / "sources.csv")
    assert len(mun) == 1741 and len(ob) == 1788 and len(summary) == 452
    assert len(roles) == 9988 and len(sources) == 7482, "use base 9108f49"

    def source(u, url):
        group = [r for r in sources if r["uid"] == u]
        for r in group:
            if r["url"] == url:
                return r["source_id"]
        n = max([int(r["source_id"][-4:]) for r in group] + [0]) + 1
        sid = f"{u}-S{n:04d}"
        sources.append(dict(uid=u, source_id=sid, url=url))
        return sid

    for row in summary:
        u = row["uid"]
        m = mun[u]
        o = ob[u]
        assert (
            not o["additional_check_source_id"]
            and not m["source_catalog"]["additional_check_url"]
        )
        assert (m["source_catalog"]["collected_url"] or "") == row["original_url"]
        assert not any(p["kind"] == "excerpt" for p in m["paragraphs"])
        day = max(x["executed_jst"][:10] for x in query_by_uid[u])
        outcome = row["not_collected_reason"]
        sid = ""
        if u in review:
            e = review[u]
            f = fetch[e["key"]]
            assert f["uid"] == u and e["quotes"] and all(s.strip() for s in e["quotes"])
            day = f["attempted_at"][:10]
            pdf = bool(e["page"])
            kind = "PDF" if pdf else "HTML"
            url = f["url"] + ("#page=" + e["page"] if pdf else "")
            title = e["title"]
            sid = source(u, url)
            flag = "primary" if not o["primary_source_id"] else "additional_check"
            if flag == "primary":
                o.update(primary_source_id=sid, primary_title=title, material_type=kind)
                m["source_catalog"]["collected_url"] = url
            else:
                o["additional_check_source_id"] = sid
                m["source_catalog"]["additional_check_url"] = url
            outcome = "再検索・原文収録（" + e["topic"] + "）"
            label = "PDF " + e["page"] + "頁" if pdf else e["topic"]
            note = e["note"]
            if pdf:
                o.update(
                    pdf_checked_on=day,
                    pdf_pages=e["page"],
                    pdf_verification_status=outcome,
                    pdf_title=title,
                    pdf_material_type=kind,
                )
            m["retrieved_date"] = day
            m["paragraphs"] = [
                dict(
                    kind="source_title", text=title, links=[dict(text=title, url=url)]
                ),
                dict(kind="source_type", text=label if pdf else kind),
            ]
            m["paragraphs"].extend(
                dict(kind="excerpt", text=s, links=[dict(text=label, url=url)])
                for s in e["quotes"]
            )
            if note:
                m["paragraphs"].append(dict(kind="note", text=note))
            roles.append(
                dict(
                    uid=u,
                    source_id=sid,
                    source_role=flag,
                    source_title=title,
                    verification_status=outcome,
                    checked_on=day,
                    legacy_table="",
                    legacy_row="",
                    change_flag="1",
                    change_description="原文未収録から更新。" + f["key"] + " " + note,
                    acquisition_method="automatic",
                    acquisition_date=day,
                )
            )
        else:
            outcome = "再検索・未収録（" + outcome + "）"
        row["source_id"] = sid
        m["source_catalog"]["source_status"] = outcome
        o.update(
            checked_on=day,
            change_flag="1",
            change_description="初回は原文未収録。"
            + outcome
            + "。検索・取得記録はrecheck_452参照。",
        )
    ids = {r["source_id"]: r["uid"] for r in sources}
    assert len(ids) == len(sources) == len({(s["uid"], s["url"]) for s in sources})
    for group, fields in [
        (
            obs,
            ["primary_source_id", "collected_source_id", "additional_check_source_id"],
        ),
        (roles, ["source_id"]),
    ]:
        for r in group:
            assert all(not r[k] or ids[r[k]] == r["uid"] for k in fields)
    for p, d in data.items():
        if any(m["municipality_code"] in query_by_uid for m in d["municipalities"]):
            p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    save(A / "summary.csv", summary)
    save(D / "sources.csv", sorted(sources, key=lambda r: r["source_id"]))
    save(D / "source_roles.csv", sorted(roles, key=lambda r: r["uid"]))
    save(D / "observations.csv", obs)
    print("sources,roles", len(sources), len(roles))


if __name__ == "__main__":
    query_by_uid = defaultdict(list)
    for x in read(A / "queries.csv"):
        query_by_uid[x["uid"]].append(x)
    apply()
