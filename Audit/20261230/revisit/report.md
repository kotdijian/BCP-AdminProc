# 既収録229自治体の再照合　2026-12-30 JST

[自治体別判定](229.csv) ／ [全抜粋の連続一致に至らなかった79件](unmatched.csv) ／ [取得先・照合番号](documents.csv) ／ [判定方法](README.md)

## 取得経路を合わせた結果

|候補群|対象|全抜粋一致|一部一致|本文あり・一致未確認|本文未取得|
|---|---:|---:|---:|---:|---:|
|再取得|135|89|2|37|7|
|再探索|94|61|0|30|3|
|計|229|150|2|67|10|

検索397回。本文取得・PDF内検索等764回のうち554回でテキスト行が返った。同一資料の再試行を含む。旧抜粋301件中196件が正規化一致。既存先のみに限ると全一致146、一部4、一致未確認28、既存先未取得51。検索先を加えて板橋区・葛飾区、さらに追加照合で多摩市・西都市を全一致とした。部分一致は狛江市と羽村市。

本文未取得は鶴岡市、会津若松市、小平市、北杜市、道志村、西宮市、淡路市、遠野市、柳津町、八丈町。別経路または手動保存版を優先する。本文ありには周辺資料のみの例も含む。79件には編集記号・リンク・抜粋省略・表組のために一致しない事例も含まれ、変更件数とは解釈できない。全一致でも見出しのみ・所掌事務のみの場合がある。案内の有無・現行性・施行日は文字列照合から推定しない。

## 個別検証

公開日や更新日は制度の開始日を示すとは限らない。初回確認から今回までに改訂されたことを示すには、同一資料の両時点の版が必要。初回に既に存在した制度の沿革、当時の抜粋で省かれた条件、部署名の併存を区別した。D番号は各リンク先のJSON内で自治体別に付番。

### 庁内連絡・条件の不整合

- **[静岡市 22100](08.json)**　静岡市報2023-03-23監査公表14号D4（PDF183–184頁）。下水道建設課が予算調整目的の文化財課照会への報告と無回答で手続不要と解し2020年度2件・2021年度1件の通知未提出。マニュアル追記。D5の地図配布とD3歴史文化課2025-10-27更新のしずマップ・窓口併用は対外案内で別工程。 [D4](<https://www.city.shizuoka.lg.jp/documents/8310/000972431.pdf>)
- **[御杖村 29386](21.json)**　2024-10-28更新の一覧D2から村教委事務局D1（2026-01-07更新）へ。包蔵地外も踏査願の見出しは1万㎡以上、本文は超える。未満は包蔵地確認。ちょうど1万㎡の取扱いに同一頁内の不整合。村への確認を要す。 [D1](<https://www.vill.mitsue.nara.jp/kurashi/annai/kyoikuiinkai/3/5/3277.html>) [D2](<https://www.vill.mitsue.nara.jp/kurashi/kosodate_kyoiku/5/index.html>)

### 窓口の移動と所管表記の差

- **[東御市 20219](08.json)**　D6令和3年度審議会の事務局は教育課文化財係。D7の2024-05-30更新組織表は文化・スポーツ振興課文化振興係が文化財を担当。D4は2026-09-14更新。D1様式で旧名らしい返信欄と後者の情報管理欄が併存。改編日・現行様式の同一性と役割分担は未確定。 [D6](<https://www.city.tomi.nagano.jp/file/135743.pdf#page=1>) [D7](<https://www.city.tomi.nagano.jp/category/soshikiitiran/101431.html>) [D1](<https://www.city.tomi.nagano.jp/file/148201.pdf#page=1>) [D4](<https://www.city.tomi.nagano.jp/category/shinseisyo/130576.html>)
- **[泉南市 27228](10.json)**　D5泉南市教育委員会2021年第10回定例会に泉佐野市との埋蔵文化財行政事務委託の議題。D2は2022-04-01から開発時の窓口が泉佐野市教育委員会文化財保護課と明記。旧記事への誘導のみでは受付先を特定できない。 [D5](<https://www.city.sennan.lg.jp/material/files/group/31/R310teirei1027.pdf#page=9>) [D2](<https://www.city.sennan.lg.jp/kakuka/kyouiku/shogaigakushu/shogaigakushusuishin/bunkazaihogo_1/1639635836299.html>)
- **[丹波篠山市 28221](21.json)**　D1は〔後略〕を除き一致。D2旧篠山市教委地域文化課（発行年未詳）に対し2017年度組織図D6は既に文化財課、2022-04-01更新D1文化財課文化財係は計画時に必ず確認・窓口来訪。旧様式の宛先に注意。改称時期未確定。 [D2](<https://www.city.tambasasayama.lg.jp/material/files/group/36/maizoubunkazainotetuduki.pdf#page=1>) [D6](<https://www.city.tambasasayama.lg.jp/material/files/group/4/Vol217_Sosikizu.pdf#page=2>) [D1](<https://www.city.tambasasayama.lg.jp/jigyoshanohohe/machizukuri_keikan/12874.html>)
- **[徳島県 36000](22.json)**　D1は2006-03-31刊行地図の案内（未来創生文化部）。D3は観光スポーツ文化部。D5にも未来創生文化部。課名は文化資源活用課で共通。更新順未確定。D2は遺跡該否を市町村担当で確認、D1は区域内届出前に市町村教委や県へ問い合わせ。段階差。 [D1](<https://www.pref.tokushima.lg.jp/ippannokata/kyoiku/bunka/2006013000035/>) [D2](<https://www.pref.tokushima.lg.jp/FAQ/docs/00023443/>) [D3](<https://www.pref.tokushima.lg.jp/FAQ/docs/00024310/>) [D5](<https://www.pref.tokushima.lg.jp/file/attachment/784019.pdf#page=2>)
- **[さぬき市 37206](22.json)**　旧抜粋は文化振興課へ事前照会。D4開発指導要綱（2018-04-01施行）は市教委と保存協議・発見時届出。D3文化財情報（2026-02-02更新）は生涯学習課。照会業務の移管日・現在の担当は未確定。 [D4](<https://www.city.sanuki.lg.jp/material/files/group/21/4300330takutitoukauhatuzigyousidouyoukou.pdf#page=4>) [D3](<https://www.city.sanuki.lg.jp/soshiki/shogaigakushu/gyomu/11/1/2217.html>)

### 受付方法・適用範囲・手続段階

- **[柏市 12217](03.json)**　生涯学習部文化課。2006-10希望者のみ→2007-04市の行政指導で原則全員。2017-01-06公開FAQは該当地・開発時必須、2021-02-26更新案内は区域内外を問わず全土木工事。FAQは他を免除しておらず説明の粒度差。 [D1](<https://www.city.kashiwa.lg.jp/bunka/about_kashiwa/culture/bunkazai/2757.html>) [D2](<https://faq2.city.kashiwa.lg.jp/faq/show/1108?back=front%2Fcategory%3Ashow&category_id=129&page=1&return_path=%2Fcategory%2Fshow%2F129%3Fpage%3D1%26site_domain%3Ddefault%26site_domain%3Ddefault%26sort%3Dsort_access%26sort_order%3Ddesc&site_domain=default&sort=sort_access&sort_order=desc>)
- **[多摩市 13224](retry01.json)**　D2教育振興課文化財係2026-12-18更新。市GIS公開に伴うLoGo照会終了の旧文一致。発掘届の電子申請フォームは別用途。 [D2](<https://www.city.tama.lg.jp/kenkofukushi/1008238/1008143/1004084.html>)
- **[瑞穂町 13303](05.json)**　教育部図書館文化財担当2025-05-07更新D1は郵送・FAX・持参。D3も窓口・FAX。旧FAQが郵送不可とは断定できず、2経路のみとする解釈を避ける。 [D1](<https://www.town.mizuho.tokyo.jp/kyoikuiinkai/culture/001/p002441.html>) [D3](<https://www.town.mizuho.tokyo.jp/kyoikuiinkai/culture/001/p002441_d/fil/shutinomaizoubuttu.pdf#page=1>)
- **[瀬戸市 23204](09.json)**　市文化課2025-11-28更新。11月末までFAX・来庁、12月1日からFAX廃止、来庁・あいち電子申請へ。電話受付なし。冒頭の掘削全件への連絡依頼と100m以上離れる等の区域外で届出不要は別手続。旧抜粋の省略を確認。 [D1](<https://www.city.seto.aichi.jp/bunya/maizoubunkazai.html>)
- **[泉大津市 27206](20.json)**　生涯学習課文化財係D2（2024-06-05）は計画時の来庁・市の地図確認。表題は範囲内向け。D1（2026-03-02）は範囲内の60日前届出と問い合わせ。〔後略〕を除き一致。手続の段階差。 [D2](<https://www.city.izumiotsu.lg.jp/kakuka/kyoikuiinkai/shogaigakushu/bunkazai/bunkazai_isekinaikouji.html>) [D1](<https://www.city.izumiotsu.lg.jp/kakuka/kyoikuiinkai/shogaigakushu/bunkazai/bunkazai_shinainoiseki.html>)
- **[香芝市 29210](11.json)**　文化財課2021年10月の問い合わせと2022-04-01更新D2。遺跡外でも開発面積1万㎡超は遺跡有無確認踏査願が必要。照会標題のみでは不足。 [D1](<https://www.city.kashiba.lg.jp/soshiki/42/7327.html>) [D2](<https://www.city.kashiba.lg.jp/soshiki/42/26764.html>)
- **[西都市 45208](retry01.json)**　社会教育課D2とD4（2024-08-22更新）で旧文一致。施工時の確認調査に先立ち、該否照会は約1/2000位置図必須、持参・郵送・FAX等。 [D2](<https://www.city.saito.lg.jp/organization/shakai-kyouiku-ka/post_1223>) [D4](<https://www.city.saito.lg.jp/kanko_bunka/bunkazai/post_1223.html>)

### 原文抽出の修正候補

- **[宮田村 20388](19.json)**　初回は英語の図面説明混入。村教委D1分布図p.1発行日未確定。「該当する場合は、教育委員会へお問い合わせの上、手続きをしてくださるようお願いします。」抽出修正候補で制度変更ではない。 [D1](<https://www.vill.miyada.nagano.jp/ck/2/files/9316570805a333d47f05ad.pdf#page=1>)

静岡市は監査で具体的な通知漏れを確認できる。御杖村はちょうど1万㎡を含むかについて村教委に運用根拠を確認する余地がある。東御市・丹波篠山市・さぬき市は旧様式の有効性、担当の移管日、送付先の切り分けが残る。資料の表現差だけで実際の誤処理を認定しない。今回、自治体への直接照会は行っていない。

## 反映履歴

|調査記録|件数|コミット|
|---|---:|---|
|[01.json](01.json) ・ [CSV](01.csv)|10|[39b82dd2](https://github.com/kotdijian/BCP-AdminProc/commit/39b82dd28fb57c6a6e42ba5c9ddd22cbd37adb41)|
|[02.json](02.json) ・ [CSV](02.csv)|10|[232e6f33](https://github.com/kotdijian/BCP-AdminProc/commit/232e6f33a6048a262467299289d680b08ec473bb)|
|[03.json](03.json) ・ [CSV](03.csv)|10|[89ec2431](https://github.com/kotdijian/BCP-AdminProc/commit/89ec2431d3514f5c2d7ccb64e72c05b9f461a2cc)|
|[04.json](04.json) ・ [CSV](04.csv)|10|[807b9ba0](https://github.com/kotdijian/BCP-AdminProc/commit/807b9ba0a93cafef24309d574a878455430702ac)|
|[05.json](05.json) ・ [CSV](05.csv)|10|[268aa75e](https://github.com/kotdijian/BCP-AdminProc/commit/268aa75ea6028175c35f6b69f5a8e8fc2c5973eb)|
|[06.json](06.json) ・ [CSV](06.csv)|10|[3bfb6585](https://github.com/kotdijian/BCP-AdminProc/commit/3bfb6585b074888a9b8de197c65140f846782bec)|
|[07.json](07.json) ・ [CSV](07.csv)|10|[78762530](https://github.com/kotdijian/BCP-AdminProc/commit/78762530f636eb782b1ee95cfe17c2169e29ae26)|
|[08.json](08.json) ・ [CSV](08.csv)|10|[d7373ded](https://github.com/kotdijian/BCP-AdminProc/commit/d7373ded8f6d92efee2b98f3bbcdd1b079513a47)|
|[09.json](09.json) ・ [CSV](09.csv)|10|[79f7627a](https://github.com/kotdijian/BCP-AdminProc/commit/79f7627ad58d2308fce02fa1b5b80d19a599988b)|
|[10.json](10.json) ・ [CSV](10.csv)|10|[7bccec9f](https://github.com/kotdijian/BCP-AdminProc/commit/7bccec9fde65425501d4384f2ebbf539ba2cb6dd)|
|[11.json](11.json) ・ [CSV](11.csv)|10|[71650232](https://github.com/kotdijian/BCP-AdminProc/commit/716502326ae1bc6ac40fcc9e17c4c4d71686c091)|
|[12.json](12.json) ・ [CSV](12.csv)|10|[5ba758e3](https://github.com/kotdijian/BCP-AdminProc/commit/5ba758e380992ffdb13fd0d0be0491603860592a)|
|[13.json](13.json) ・ [CSV](13.csv)|10|[ed6a2a80](https://github.com/kotdijian/BCP-AdminProc/commit/ed6a2a8062dadf7e5c96e13e0807097cc93573cd)|
|[14.json](14.json) ・ [CSV](14.csv)|10|[1222a284](https://github.com/kotdijian/BCP-AdminProc/commit/1222a284f33a6ebbe5153b61d5543f3678b32cad)|
|[15.json](15.json) ・ [CSV](15.csv)|10|[6c2b9857](https://github.com/kotdijian/BCP-AdminProc/commit/6c2b9857132f708e35be2c1de4b787bba79a061c)|
|[16.json](16.json) ・ [CSV](16.csv)|10|[e1353524](https://github.com/kotdijian/BCP-AdminProc/commit/e1353524036cda256a4205099446794dda6a43d4)|
|[17.json](17.json) ・ [CSV](17.csv)|10|[1cfea6ec](https://github.com/kotdijian/BCP-AdminProc/commit/1cfea6eca2ebeba76df8532fb980fbe5ed65db59)|
|[18.json](18.json) ・ [CSV](18.csv)|10|[0ff7fd15](https://github.com/kotdijian/BCP-AdminProc/commit/0ff7fd15b64269498e2b3f8c7a6a7c7cbc0412c3)|
|[19.json](19.json) ・ [CSV](19.csv)|10|[dddac43f](https://github.com/kotdijian/BCP-AdminProc/commit/dddac43f44e56f50e02eafd9f2fd34291e9091e5)|
|[20.json](20.json) ・ [CSV](20.csv)|10|[958cccfd](https://github.com/kotdijian/BCP-AdminProc/commit/958cccfd2347beb753202352c833787226bf65f6)|
|[21.json](21.json) ・ [CSV](21.csv)|10|[9db5756d](https://github.com/kotdijian/BCP-AdminProc/commit/9db5756d99ce3363bf5bed3eb89f257b6617d449)|
|[22.json](22.json) ・ [CSV](22.csv)|10|[484aa38a](https://github.com/kotdijian/BCP-AdminProc/commit/484aa38a660df61494b6f31bb5f74f94c1e3e2d6)|
|[23.json](23.json) ・ [CSV](23.csv)|9|[fa9c609f](https://github.com/kotdijian/BCP-AdminProc/commit/fa9c609f6edb4c6330fd0b733e2b6e5af178793b)|
|[retry01.json](retry01.json) ・ [CSV](retry01.csv)|10|[e3208d6f](https://github.com/kotdijian/BCP-AdminProc/commit/e3208d6f3a27d4b0192c51a3092bfcb5d8adfcab)|
|[retry02.json](retry02.json) ・ [CSV](retry02.csv)|3|[568e8f04](https://github.com/kotdijian/BCP-AdminProc/commit/568e8f042e683f2e305b0ed8cd526a9fece7851c)|
