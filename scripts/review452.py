"""Generate local review extracts. These are unverified candidates, never automatic quotes."""

from collect452 import *


def main():
    rows = []
    for item in records():
        key = item["key"]
        pages = list(enumerate((C / (key + ".txt")).read_text().split("\f"), 1))
        pages.extend(
            (int(p.name.split(".")[-2][1:]), p.read_text())
            for p in sorted(C.glob(key + ".p*.ocr"))
        )
        for n, page in pages:
            text = re.sub(r"\s", "", page)
            best = -1
            for m in re.finditer(
                "埋蔵文化財|包蔵地|遺跡地図|遺跡の有無|遺跡分布図|埋文", text
            ):
                excerpt = text[max(0, m.start() - 68) : m.end() + 95]
                score = sum(
                    bool(re.search(pattern, excerpt))
                    for pattern in [
                        "包蔵地|遺跡地図",
                        "工事|開発|建築",
                        "照会|確認|協議",
                        "ください|下さい|事前",
                        "相談|問い合わせ|お問合せ|お尋ね",
                        "該当|有無|届出",
                        "照会|ご確認|ご相談|有無|確認してください",
                        "地図|分布図|マップ",
                    ]
                )
                if score >= best:
                    best, candidate = score, excerpt
            if best >= 0:
                rows.append(
                    dict(
                        uid=item["uid"],
                        key=key,
                        page=n,
                        priority=best,
                        context=candidate,
                    )
                )
    (C / "review.json").write_text(
        json.dumps(
            sorted(rows, key=lambda x: (x["uid"], -x["priority"])),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
