"""Generate the six case rows and linked source guide from reviewed evidence."""
from review import *
a=json.loads((here/'osaka.json').read_text())
index={q['key']+'.'+str(h['rank']):h['url'] for q in a['queries']+[dict(key='orig',hits=a['registered'])] for h in q['hits']}
docs={d['id']:d for d in a['documents']}
assert all(index[k.split('/')[0]]==d['url'] for k,d in docs.items())
rows=[]
def link(k):
    assert docs[k]['lines']
    return f"[{k}](<{docs[k]['url']}>)"
body=f"""# 大阪府の埋蔵文化財事務委託　6市町の個別確認

2026-12-30 JST ｜ [比較表](osaka.csv) ／ [検索・閲覧記録と判読データ](osaka.json)

[大阪府事務委託一覧]({docs['o8.3']['url']})の埋蔵文化財2行は、ともに地方自治法252条の14に基づく一部委託で開始日が2022-04-01。照会対象地の自治体コードを維持し、受託団体コードを別に持たせた。これら6市町は79件に含まない。

## 泉州南埋蔵文化財行政広域連携事業

泉佐野市の会議録（{link('o1.5//331')} PDF p.11）では共同設置と区別し、事務・国庫補助金の一元化を説明。教育事務点検評価（{link('o15.2//390')} PDF pp.14–15）も3市1町の事業を記録。泉南市の議案書規約案と阪南市の告示は、調査から報告書作成までの委託範囲と除外事項が整合する。田尻町について同一条文とは推定していない。

窓口は泉佐野市上之郷2023-1、分室電話072-468-2666。2026年4月の組織移管後も同じ番号。市案内の業務開始8時45分と届出書類の受付開始9時は表題が異なる。委託、部署の移管、資料の表記更新を分ける。泉佐野市の市域外へのGIS提供範囲や500㎡超の試掘依頼の適用は委託元ごとに別の根拠が必要。

"""
for u,name,role,receiver,desk,history,edit,keys in a['cases']:
    assert initial[u][2]==name and receiver in ('27213','27202')
    assert u not in {x['uid'] for x in target}
    if u=='27225':body+='## 高石市から岸和田市への事務委託\n\n泉州南の事業とは別の規約。両市で照会票を区別している。所在地に応じた様式選択が必要。\n\n'
    body+=f'### {name}（{u}）\n\n{history}\n\n**記録上の対応**　{edit}\n\n'+ ' ・ '.join(map(link,keys.split()))+'\n\n'
    rows.append(dict(uid=u,name=name,role=role,receiver_uid=receiver,start='2022-04-01',office=desk,history=history,action=edit,evidence='o8.3 '+keys))
assert len(set(r['uid'] for r in rows))==6
save(here/'osaka.csv',rows)
(here/'osaka.md').write_text(body+'## 点検上の判断\n\n泉南市・阪南市と受託市の一部に旧名称が残る。更新時の突合が必要な箇所として扱う。届出の誤送付、受理拒否、処理漏れを裏付ける資料は今回確認していない。高石市・岸和田市は地図・照会票・届出先が役割別に分かれ、相反する指示は見当たらない。\n')
