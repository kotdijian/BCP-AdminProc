"""Validate the independent review CSV after completion. Never imputes from model outputs."""
import csv, json, re, sys
from pathlib import Path


# Keys are zero-based columns in the independent review sheet.
ANSWERS = {
    2: {
        "はい、求めている（推奨も含む）": "要請",
        "問い合わせもできると案内しているだけ": "任意",
        "包蔵地に該当するかどうかの説明はあるが、問い合わせの案内はない": "なし",
        "案内はあるが、求めているか曖昧": "不明",
        "抜粋に包蔵地に該当するかどうかの確認方法が書かれていない": "本文不足"
    },
    3: {
        "「全件」「区域外も」などと明記": "A1",
        "全件とは書かず広く呼びかけている": "A2",
        "全件の明記と一般的な呼びかけの両方": "A1+A2",
        "全般への呼びかけはない": "該当なし"
    },
    4: {
        "B1 包蔵地の中": "B1",
        "B2 境界付近・隣接地・指定地域など": "B2",
        "B3 地図などで判断できないとき": "B3",
        "B4 面積・掘削・工事の種類など": "B4",
        "B5 取引・証明・詳細確認など": "B5",
        "特定の条件は示されていない": "該当なし"
    },
    6: {
        "はい、自分で確認すればよい": "可",
        "いいえ、自治体への確認が必要": "不可",
        "原文からは分からない": "不明"
    },
    7: {
        "必須（必ず・必要です）": "3 必須",
        "依頼（してください・お願いします）": "2 依頼",
        "推奨（お勧めします・望ましい）": "1 推奨",
        "任意（受付案内・自己確認で可）": "0 任意",
        "判断できない・該当する文言がない": "NA 判定不能"
    }
}


# Accept older exports without displaying retired labels in new forms.
_LEGACY_Q1 = {
    "該否の説明はあるが、問い合わせの案内はない": "なし",
    "抜粋に該否確認の案内がない": "本文不足",
}


def convert(cells):
    q1,q2,q3,extra,q4,q5 = [ANSWERS.get(i, {}).get(x.strip(), x.strip())
                               for i, x in enumerate(cells, 2)]
    q1 = _LEGACY_Q1.get(q1, q1)
    if q1 not in ('要請','任意','なし','不明','本文不足') or q2 not in ('A1','A2','A1+A2','該当なし'):
        raise ValueError('Q1・Q2を確認')
    if q4 not in ('可','不可','不明') or q5 not in ('3 必須','2 依頼','1 推奨','0 任意','NA 判定不能'):
        raise ValueError('Q4・Q5を確認')
    terms=[] if q3=='該当なし' else [q3]
    if extra:
        if not terms:
            raise ValueError('Q3の先頭条件なし')
        terms.extend(re.split(r'[、,|\s]+',extra))
    if len(set(terms))!=len(terms) or any(not re.fullmatch('B[1-5]',x) for x in terms):
        raise ValueError('Q3の条件を確認')
    n=q5.split()[0]
    if q2!='該当なし' or terms:
        if q1!='要請' or n=='0':
            raise ValueError('個別の要請と適用条件を確認')
        codes=q2.split('+') if q2!='該当なし' else sorted(terms)
        return codes[0][0],'|'.join(codes),n
    if q1=='本文不足':
        if n!='NA' or q4=='可':
            raise ValueError('本文不足の判断を確認')
        return 'U','','NA'
    if q4=='可' and q1 in ('任意','なし'):
        if n!='0':
            raise ValueError('自己確認と強度を確認')
        return 'C','','0'
    return 'D','',n


if __name__=='__main__':
    folder=Path(sys.argv[1])
    blind={x['id']:x['text'] for x in json.loads((folder/'blind.json').read_text())}
    with open(sys.argv[2],encoding='utf-8-sig',newline='') as f:
        rows=csv.reader(f)
        next(rows)
        seen=set()
        data=[]
        for row in rows:
            if not any(row):
                continue
            code=row[0]
            if code in seen or code not in blind or row[1]!=blind[code]:
                raise ValueError(f'{code} ID重複または原文不一致')
            seen.add(code)
            try:
                data.append([code,*convert(row[2:8])])
            except ValueError as e:
                raise ValueError(f'{code} {e}') from e
    if seen!=set(blind):
        raise ValueError('ID欠落')
    with (folder/'reviewed.csv').open('x',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['id','class','sub','strength'])
        w.writerows(data)
