"""Run from the repository root. Python 3.11+, BeautifulSoup, curl, Poppler."""

from pathlib import Path
import json, csv, sys, re, subprocess, hashlib, datetime, concurrent.futures, os
from urllib.parse import urlsplit, urljoin, urldefrag
from bs4 import BeautifulSoup

D = Path("SourceMetadata")
C = Path(".cache452")
C.mkdir(exist_ok=True)


def read(path):
    with open(path, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with open(path, "w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def now():
    return datetime.datetime.now(
        datetime.timezone(datetime.timedelta(hours=9))
    ).isoformat(timespec="seconds")


def targets():
    exclude = {
        r["uid"]
        for r in read(D / "source_roles.csv")
        if r["source_role"] == "municipality_pdf_recheck"
    } | {r["uid"] for r in read(D / "search_review.csv")}
    out = []
    extra = {
        "01219": "mombetsu.jp",
        "01392": "town.suttu.lg.jp",
        "01483": "town.tomamae.lg.jp",
        "01512": "town.hamatonbetsu.hokkaido.jp",
        "01584": "town.toyako.hokkaido.jp",
        "01608": "samani.jp",
        "01661": "town.kushiro.lg.jp",
        "02367": "vill.inakadate.lg.jp",
        "02424": "vill.higashidoori.lg.jp",
        "05213": "city.kitaakita.akita.jp",
        "20307": "kitaaiki.jp",
        "20404": "town.anan.nagano.jp",
        "20602": "vill.sakae.nagano.jp",
        "21504": "hichiso.jp",
        "24562": "town.kiho.lg.jp",
        "30382": "town.hidaka.wakayama.jp",
        "33586": "vill.shinjo.okayama.jp",
        "40609": "akamura.net",
        "46303": "mishimamura.com",
    }
    for p in sorted(Path("TextExamples").glob("*.json")):
        x = json.loads(p.read_text())
        for m in x["municipalities"]:
            u = m["municipality_code"]
            if u in exclude or any(
                a["kind"] == "excerpt" and a["text"].strip() for a in m["paragraphs"]
            ):
                continue
            n = m["municipality_name"]
            url = m["source_catalog"]["collected_url"] or ""
            host = urlsplit(url).hostname or ""
            pref = x["prefecture_name"]
            q = (
                "site:" + host.removeprefix("www.") if host else pref + ' "' + n + '"'
            ) + ' "埋蔵文化財" 包蔵地 照会 土木工事 事前確認'
            domain = host.removeprefix("www.") if host else extra[u]
            q3 = (
                f'site:{domain} "包蔵地" "工事" OR "照会" OR "確認" OR "届出"'
                if host
                else f"{pref} {n} 公式 教育委員会 文化財"
            )
            q4 = (
                ""
                if host
                else f'site:{domain} "埋蔵文化財" 包蔵地 照会 土木工事 事前確認'
            )
            out.append(
                dict(
                    uid=u,
                    pref=pref,
                    name=n,
                    url=url,
                    host=host,
                    domain=domain,
                    q5=f"site:{domain} 埋蔵文化財 遺跡 工事 相談 -filetype:pdf",
                    q=q,
                    q3=q3,
                    q4=q4,
                    q2=f'{pref} "{n}" "埋蔵文化財" 遺跡地図 開発 確認 問い合わせ 教育委員会 -site:sitereports.nabunken.go.jp',
                )
            )
    assert len(out) == len({r["uid"] for r in out}) == 452 and len(exclude) == 149
    save(C / "targets.csv", out)
    (C / "queries.json").write_text(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__" and sys.argv[1] == "prepare":
    targets()


def fetch(job):
    uid, route, url, parent, anchor = job
    url = urldefrag(url)[0]
    key = (
        uid
        + ("_retry" if route == "再試行" else "_")
        + hashlib.sha256(url.encode()).hexdigest()[:16]
    )
    raw = C / (key + ".raw")
    out = C / (key + ".json")
    if out.exists():
        return json.loads(out.read_text())
    assert urlsplit(url).scheme in ("http", "https")
    t = now()
    p = subprocess.run(
        [
            "curl",
            *(["-b", ""] if route == "再試行" else []),
            "-sS",
            "-L",
            "--proto",
            "=http,https",
            "--max-redirs",
            "5",
            "--max-filesize",
            "25000000",
            "--connect-timeout",
            "7",
            "--max-time",
            "45" if route == "再試行" else "22",
            "-o",
            str(raw),
            "-w",
            "%{http_code}\t%{url_effective}\t%{content_type}\t%{num_redirects}",
            url,
        ],
        capture_output=True,
    )
    status, end, mime, redirects = p.stdout.decode(errors="replace").split("\t")
    data = raw.read_bytes() if raw.exists() else b""
    a = dict(
        uid=uid,
        key=key,
        route=route,
        url=url,
        parent=parent,
        anchor=anchor,
        attempted_at=t,
        http=status,
        end_url=end,
        mime=mime,
        redirects=redirects,
        curl_exit=p.returncode,
        size=len(data),
        sha256=hashlib.sha256(data).hexdigest() if data else "",
        result="HTTP " + status,
        title="",
        chars=0,
    )
    links = []
    txt = ""
    if p.returncode:
        a["result"] = "curl " + str(p.returncode)
    elif status == "200":
        if b"%PDF-" in data[:1024]:
            z = subprocess.run(
                ["pdftotext", "-layout", str(raw), "-"], capture_output=True
            )
            txt = z.stdout.decode(errors="replace")
            a["result"] = "PDF" if txt.strip() else "PDF文字抽出不能"
        elif "html" in mime.lower() or b"<html" in data[:500].lower():
            s = BeautifulSoup(data, "html.parser")
            a["title"] = s.title.get_text(strip=True)[:200] if s.title else ""
            for tag in s.select("a[href]"):
                label = tag.get_text(" ", strip=True) or " ".join(
                    i.get("alt", "") for i in tag.select("img")
                )
                href = urldefrag(urljoin(end, tag["href"].strip()))[0]
                if href.startswith(("http://", "https://")) and href != end and label:
                    links.append((href, label[:180]))
            for tag in s.select("script,style,nav,header,footer,noscript"):
                tag.decompose()
            txt = s.get_text("\n", strip=True)
            a["result"] = "HTML"
            if re.search(
                "ページが見つかりません|お探しのページは|404 Not Found|ページが存在しません|ページを表示できません",
                a["title"] + txt[:400],
                re.I,
            ):
                a["result"] = "疑似404"
        else:
            a["result"] = "他形式"
    a["chars"] = len(txt.strip())
    (C / (key + ".txt")).write_text(txt)
    (C / (key + ".links")).write_text(json.dumps(links, ensure_ascii=False))
    out.write_text(json.dumps(a, ensure_ascii=False))
    return a


def run(jobs):
    with concurrent.futures.ThreadPoolExecutor(15) as pool:
        for i, a in enumerate(pool.map(fetch, jobs)):
            if i % 50 == 0:
                print(i, a["result"], flush=True)


def original():
    run(
        [
            (x["uid"], "登録", x["url"], "", "")
            for x in read(C / "targets.csv")
            if x["url"]
        ]
    )


if __name__ == "__main__" and sys.argv[1] == "original":
    original()


def records():
    return [json.loads(p.read_text()) for p in sorted(C.glob("?????_*.json"))]


def search_log():
    queries = []
    hits = []
    for f in sorted(C.glob("q*.json")):
        if not re.fullmatch("q[0-9]+", f.stem):
            continue
        for x in json.loads(f.read_text()):
            qid = x["uid"] + "-" + x["field"]
            queries.append(
                dict(
                    uid=x["uid"],
                    query_id=qid,
                    executed_jst=x["time"],
                    query=x["q"],
                    returned=len(x["hits"]),
                    error=x["err"],
                )
            )
            for i, y in enumerate(x["hits"]):
                title = re.sub(r"[\x00-\x1f]", " ", y["title"]).strip()
                if title.startswith(("=", "+", "-", "@")):
                    title = "'" + title
                hits.append(
                    dict(
                        uid=x["uid"],
                        query_id=qid,
                        rank=i + 1,
                        title=title,
                        url=y["url"],
                        terms=" ".join(y["terms"]),
                    )
                )
    return queries, hits


def score(x):
    title = x["title"]
    terms = x["terms"] + " " + title
    return (
        10 * bool(re.search("埋蔵文化財|包蔵地|遺跡地図|埋文", title))
        + 6 * bool(re.search("照会|事前相談|事前協議|遺跡地図|試掘|発掘届", terms))
        + 3 * bool(re.search("包蔵地|有無|分布図", terms))
        + 2 * bool(re.search("埋蔵文化財", terms))
        + 3 * bool(re.search("建築|開発行為|工事|手続|届出|問い合わせ", terms))
        - 5 * bool(re.search("防災|議事|災害|会議録|調査報告書|入札|予算", title))
        + 3 * (".pdf" not in x["url"].lower())
    )


def candidates():
    _, hits = search_log()
    done = {(x["uid"], x["url"]) for x in records()}
    jobs = []
    for r in read(C / "targets.csv"):
        u = r["uid"]
        host = r["domain"]
        picked = set()
        for x in sorted((x for x in hits if x["uid"] == u), key=score, reverse=True):
            url = urldefrag(x["url"])[0]
            site = urlsplit(url).hostname or ""
            if not host or not (site == host or site.endswith("." + host)):
                continue
            if url in picked or url == r["url"]:
                continue
            if score(x) < 5 or (picked and score(x) < 10):
                continue
            picked.add(url)
            if (u, url) not in done:
                jobs.append(
                    (u, x["query_id"] + "#" + str(x["rank"]), url, "", x["title"])
                )
            if len(picked) == 3:
                break
    print("search candidates", len(jobs), flush=True)
    run(jobs)


if __name__ == "__main__" and sys.argv[1] == "search":
    candidates()


def follow():
    rr = records()
    done = {(x["uid"], x["url"]) for x in rr}
    jobs = []
    for x in rr:
        if x["result"] != "HTML" or x["route"].startswith("リンク"):
            continue
        links = json.loads((C / (x["key"] + ".links")).read_text())
        n = 0
        for url, name in links:
            if not re.search(
                "埋蔵文化財|包蔵地|遺跡地図|遺跡分布|埋文|遺跡の有無|発掘届|開発行為.*手続|文化財保護法|埋蔵物|文化財に関する手続",
                name,
            ):
                continue
            if re.search("講座|企画展|発掘調査報告|研究紀要|入札|発掘作業員", name):
                continue
            u = x["uid"]
            if (u, url) in done or not urlsplit(url).hostname:
                continue
            if urlsplit(url).hostname.removeprefix("www.") != urlsplit(
                x["end_url"]
            ).hostname.removeprefix("www."):
                continue
            jobs.append((u, "リンク", url, x["end_url"], name))
            done.add((u, url))
            n += 1
            if n >= 5:
                break
    print(len(jobs), flush=True)
    run(jobs)


if __name__ == "__main__" and sys.argv[1] == "links":
    follow()


def retry():
    run(
        [
            (x["uid"], "再試行", x["url"], x["key"], x["anchor"])
            for x in records()
            if x["result"] in ("curl 28", "curl 47", "HTTP 503")
            and x["route"] != "再試行"
        ]
    )


if __name__ == "__main__" and sys.argv[1] == "retry":
    retry()


def ocr():
    _, hits = search_log()
    for x in records():
        if x["result"] != "PDF文字抽出不能":
            continue
        pages = set()
        for h in hits:
            if h["uid"] == x["uid"] and urldefrag(h["url"])[0] == x["url"]:
                pages.update(int(p) for p in re.findall(r"#page=(\d+)", h["url"]))
        for pg in sorted(pages or {1})[:3]:
            base = C / (x["key"] + ".p" + str(pg))
            if Path(str(base) + ".ocr").exists():
                continue
            z = subprocess.run(
                [
                    "pdftoppm",
                    "-f",
                    str(pg),
                    "-l",
                    str(pg),
                    "-singlefile",
                    "-scale-to",
                    "2100",
                    "-png",
                    str(C / (x["key"] + ".raw")),
                    str(base),
                ],
                capture_output=True,
            )
            if z.returncode:
                continue
            o = subprocess.run(
                ["tesseract", str(base) + ".png", "stdout", "-l", "jpn"],
                env=dict(os.environ, OMP_THREAD_LIMIT="1"),
                capture_output=True,
            )
            if not o.returncode:
                Path(str(base) + ".ocr").write_bytes(o.stdout)


if __name__ == "__main__" and sys.argv[1] == "ocr":
    ocr()


def supplement():
    _, hits = search_log()
    done = {(x["uid"], x["url"]) for x in records()}
    jobs = [
        (
            "23208",
            "23208-q2#1",
            "https://www.tsushima-bunka.jp/todokede/",
            "https://www.city.tsushima.lg.jp/shokai/bunka/maizou.html",
            "埋蔵文化財届出について",
        )
    ]
    for r in read(C / "targets.csv"):
        u = r["uid"]
        domain = r["domain"]
        options = []
        for x in hits:
            if x["query_id"] != u + "-q5":
                continue
            url = urldefrag(x["url"])[0]
            site = urlsplit(url).hostname or ""
            if (u, url) in done or not (site == domain or site.endswith("." + domain)):
                continue
            if not re.search(
                "埋蔵文化財|包蔵地|有無照会|遺跡地図|開発行為|発掘届|文化財保護法|分布図",
                x["title"] + x["terms"],
            ):
                continue
            if score(x) < 7:
                continue
            options.append(x)
        for x in sorted(options, key=score, reverse=True)[:2]:
            jobs.append(
                (u, x["query_id"] + "#" + str(x["rank"]), x["url"], "", x["title"])
            )
    print("additional", len(jobs), flush=True)
    run(jobs)


if __name__ == "__main__" and sys.argv[1] == "supplement":
    supplement()


def expand():
    _, hits = search_log()
    domain = {x["uid"]: x["domain"] for x in read(C / "targets.csv")}
    done = {(x["uid"], x["url"]) for x in records()}
    jobs = []
    for x in hits:
        u = x["uid"]
        url = urldefrag(x["url"])[0]
        host = urlsplit(url).hostname or ""
        if (u, url) in done or not (
            host == domain[u] or host.endswith("." + domain[u])
        ):
            continue
        if "埋蔵文化財" in x["terms"] and re.search(
            "照会|遺跡地図|事前相談|事前協議|分布図|発掘届|試掘", x["terms"]
        ):
            jobs.append((u, x["query_id"] + "#" + str(x["rank"]), url, "", x["title"]))
            done.add((u, url))
    run(jobs)


if __name__ == "__main__" and sys.argv[1] == "expand":
    expand()
