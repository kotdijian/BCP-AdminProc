"""JSONL search adapter. A local provider command receives one request on stdin.
Pass an implementation for the search service you are authorized to use.
"""

import json, sys, subprocess, re
from collect452 import C, read, now


def requests():
    for key in ["q", "q2", "q3", "q4", "q5"]:
        for r in read(C / "targets.csv"):
            if r[key]:
                yield dict(
                    uid=r["uid"], field=key, q=r[key], n_results=5, n_tokens=1600
                )


def parse_search_text(text):
    """Parse text blocks returned by the search service; do not retain snippets."""
    blocks = list(re.finditer(r"^(.*)\((https?://[^\n]+)\)\n【([^】]+)】", text, re.M))
    if not blocks and "No results" not in text:
        raise ValueError("unknown response")
    hits = []
    for i, m in enumerate(blocks):
        section = text[m.end() : blocks[i + 1].start() if i + 1 < len(blocks) else None]
        snippet = re.sub(r"^.*?Source query: .*?;\s*", "", section)
        terms = re.findall(
            "包蔵地|埋蔵文化財|照会|土木工事|事前相談|事前協議|遺跡地図|お問い合わせ|発掘届|有無|該当|開発行為|試掘|工事着手|文化財保護法|確認申請|教育委員会|分布図",
            snippet,
        )
        hits.append(
            dict(title=m[1].strip()[:110], url=m[2], terms=list(dict.fromkeys(terms)))
        )
    return hits


def main():
    for req in requests():
        msg = json.dumps(req, ensure_ascii=False)
        if not sys.argv[1:]:
            print(msg)
            continue
        path = C / (
            "q9"
            + req["uid"]
            + str(["q", "q2", "q3", "q4", "q5"].index(req["field"]))
            + ".json"
        )
        if path.exists():
            continue
        stamp = now()
        try:
            res = subprocess.run(
                sys.argv[1:],
                input=msg,
                text=True,
                capture_output=True,
                check=True,
                timeout=120,
            )
            payload = json.loads(res.stdout)
            hits = (
                payload["hits"]
                if "hits" in payload
                else parse_search_text(payload["text"])
            )[:5]
            assert all(
                isinstance(h["terms"], list)
                and isinstance(h["title"], str)
                and h["url"].startswith(("https://", "http://"))
                for h in hits
            )
            err = ""
        except Exception as exc:
            hits = []
            err = type(exc).__name__
        path.write_text(
            json.dumps([dict(req, time=stamp, hits=hits, err=err)], ensure_ascii=False)
        )


if __name__ == "__main__":
    main()
