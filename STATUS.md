# 全国調査の再開地点

2026-12-30 JST ｜ 資料収集・整備 ｜ A3-20261230-15 完了

最新入力版 [1af2725](https://github.com/kotdijian/BCP-AdminProc/commit/1af27259c2765d44713d6fb38083be8ca3481772)。再開時は最新mainを確認。全国1,788自治体中、原文あり1,345（都道府県47、市区町村1,298）、なし443。該否照会の判定は保留。

[TASKS.csv](TASKS.csv) は開始時517件を固定。done 448（collected 74、no_excerpt 374）、pending 69。自動未着手16（A1 0、A2 0、A3 3、A4 10、A5 3）、個別精査18（M1 8、M2 10）、ユーザー35（M3 10、M4 25）。

## 次の一手

A3の未着手先頭3件（47358 北大東村〜47360 伊是名村） [手順](scripts/README.md) を参照。M1・M2は別バッチ。M3・M4は元表P・Q列をUIDで照合。未入力は保留。既収録分の取得方法再点検・再分類・比較分析は保留。

## A1の記録

|計画|自治体|検索結果延べ|検索0件の自治体|本文確認延べ|採録自治体|
|---|---:|---:|---:|---:|---:|
|[A1-20261229-01](SourceMetadata/recheck_517/A1-20261229-01/plan.json)|10|26|3|6|2|
|[A1-20261229-02](SourceMetadata/recheck_517/A1-20261229-02/plan.json)|10|18|3|4|0|
|[A1-20261229-03](SourceMetadata/recheck_517/A1-20261229-03/plan.json)|10|34|1|7|3|
|[A1-20261229-04](SourceMetadata/recheck_517/A1-20261229-04/plan.json)|10|26|4|8|3|
|[A1-20261229-05](SourceMetadata/recheck_517/A1-20261229-05/plan.json)|10|23|3|5|0|
|[A1-20261229-06](SourceMetadata/recheck_517/A1-20261229-06/plan.json)|10|31|2|11|3|
|[A1-20261229-07](SourceMetadata/recheck_517/A1-20261229-07/plan.json)|10|21|3|7|2|
|[A1-20261229-08](SourceMetadata/recheck_517/A1-20261229-08/plan.json)|10|20|4|5|2|
|[A1-20261229-09](SourceMetadata/recheck_517/A1-20261229-09/plan.json)|10|29|4|8|3|
|[A1-20261229-10](SourceMetadata/recheck_517/A1-20261229-10/plan.json)|2|0|2|0|0|

02〜10は82自治体、検索結果延べ202件、0件26自治体、本文確認延べ55件、原文追加16自治体。06の松崎町は前後の再点検で第52項を追加採録。旧判断はUID別JSONのreview_historyに保存。修正前の10反映版は3747b12。再現時はaf76f5bから最新のログで02〜10を順次適用する。02以降は検索対象・条件を af76f5b で固定し、反映は各計画の base から順次実施。各1式、上位5件、新規候補の本文確認は最大2件。本文は部分確認。検索結果だけでは採録せず、未採録は記載不存在を意味しない。適用条件は個別注記を参照。表示表題は検索見出しの一部を含む。各回に中断再開・重複防止、再生成一致、初回記録・対象外差分・UID・出典を検査。

## A2の記録

前回の本文キャッシュは非公開で再利用できず、台帳のURLから再取得。旧版との同一性は未確認。再取得失敗と本文内の未検出はUID別ログで区別。未採録でも記載不存在を意味しない。原文は1自治体1抜粋を選択し、限定条件を注記。取得・検索結果は延べ数。

|計画|対象|元資料取得（画像含む）|検索結果|検索0件の自治体|代替本文取得|採録自治体|
|---|---:|---:|---:|---:|---:|---:|
|[A2-20261230-01](SourceMetadata/recheck_517/A2-20261230-01/plan.json)|10|10|11|4|1|1|
|[A2-20261230-02](SourceMetadata/recheck_517/A2-20261230-02/plan.json)|10|10|12|6|6|2|
|[A2-20261230-03](SourceMetadata/recheck_517/A2-20261230-03/plan.json)|10|10|19|2|6|1|
|[A2-20261230-04](SourceMetadata/recheck_517/A2-20261230-04/plan.json)|10|10|7|5|4|3|
|[A2-20261230-05](SourceMetadata/recheck_517/A2-20261230-05/plan.json)|10|10|11|5|4|0|
|[A2-20261230-06](SourceMetadata/recheck_517/A2-20261230-06/plan.json)|10|10|13|5|5|2|
|[A2-20261230-07](SourceMetadata/recheck_517/A2-20261230-07/plan.json)|10|10|14|5|5|2|
|[A2-20261230-08](SourceMetadata/recheck_517/A2-20261230-08/plan.json)|10|10|18|4|6|2|
|[A2-20261230-09](SourceMetadata/recheck_517/A2-20261230-09/plan.json)|10|10|6|7|4|3|
|[A2-20261230-10](SourceMetadata/recheck_517/A2-20261230-10/plan.json)|10|10|13|5|7|4|
|[A2-20261230-11](SourceMetadata/recheck_517/A2-20261230-11/plan.json)|10|10|17|3|7|1|
|[A2-20261230-12](SourceMetadata/recheck_517/A2-20261230-12/plan.json)|10|10|13|4|3|3|
|[A2-20261230-13](SourceMetadata/recheck_517/A2-20261230-13/plan.json)|10|10|14|7|5|4|
|[A2-20261230-14](SourceMetadata/recheck_517/A2-20261230-14/plan.json)|10|10|15|3|8|4|
|[A2-20261230-15](SourceMetadata/recheck_517/A2-20261230-15/plan.json)|10|10|22|2|8|5|
|[A2-20261230-16](SourceMetadata/recheck_517/A2-20261230-16/plan.json)|10|10|19|3|6|2|
|[A2-20261230-17](SourceMetadata/recheck_517/A2-20261230-17/plan.json)|10|10|4|6|0|1|
|[A2-20261230-18](SourceMetadata/recheck_517/A2-20261230-18/plan.json)|10|10|15|6|5|3|
|[A2-20261230-19](SourceMetadata/recheck_517/A2-20261230-19/plan.json)|10|9|16|3|5|3|
|[A2-20261230-20](SourceMetadata/recheck_517/A2-20261230-20/plan.json)|10|9|5|8|3|2|
|[A2-20261230-21](SourceMetadata/recheck_517/A2-20261230-21/plan.json)|6|6|19|1|6|3|
|合計|206|204|283|94|104|51|

A2は元資料29、代替22の計51自治体・51抜粋を追加。未採録155。検索0件は指定式についての結果。代替本文取得は views の成功回数で、個別の追跡は supplement を参照。主取得欄の204件には安平町の画像確認を含む。ほかに相良村は別経路で条例本文、いちき串木野市は画像で該当頁を確認。斜里町と安平町の再確認前の記録は review_history に保持。全体の再生成には 7eb426e と最新のA2ログを用いる。過年度の資料・個別分野の案内・県作成資料は各注記を確認し、現行の全件照会方針とは区別。

## A3の記録

各4式、各上位5件。過去の取得履歴を照合し、検索から最大3資料、登録ページから関連する未取得リンク最大2件を確認。取得は延べ数。検索断片のみの資料、該否確認に関係しない実績などは採録しない。未採録は案内の不存在を意味しない。

|計画|対象|検索結果|検索候補本文取得|登録先リンク本文取得|採録自治体|
|---|---:|---:|---:|---:|---:|
|[A3-20261230-01](SourceMetadata/recheck_517/A3-20261230-01/plan.json)|10|69|12|9|0|
|[A3-20261230-02](SourceMetadata/recheck_517/A3-20261230-02/plan.json)|10|55|7|11|0|
|[A3-20261230-03](SourceMetadata/recheck_517/A3-20261230-03/plan.json)|10|61|13|5|0|
|[A3-20261230-04](SourceMetadata/recheck_517/A3-20261230-04/plan.json)|10|74|14|11|0|
|[A3-20261230-05](SourceMetadata/recheck_517/A3-20261230-05/plan.json)|10|82|18|10|0|
|[A3-20261230-06](SourceMetadata/recheck_517/A3-20261230-06/plan.json)|10|70|12|5|0|
|[A3-20261230-07](SourceMetadata/recheck_517/A3-20261230-07/plan.json)|10|66|14|5|0|
|[A3-20261230-08](SourceMetadata/recheck_517/A3-20261230-08/plan.json)|10|64|7|3|2|
|[A3-20261230-09](SourceMetadata/recheck_517/A3-20261230-09/plan.json)|10|93|23|7|1|
|[A3-20261230-10](SourceMetadata/recheck_517/A3-20261230-10/plan.json)|10|58|9|5|1|
|[A3-20261230-11](SourceMetadata/recheck_517/A3-20261230-11/plan.json)|10|66|11|7|0|
|[A3-20261230-12](SourceMetadata/recheck_517/A3-20261230-12/plan.json)|10|64|20|2|1|
|[A3-20261230-13](SourceMetadata/recheck_517/A3-20261230-13/plan.json)|10|74|10|6|0|
|[A3-20261230-14](SourceMetadata/recheck_517/A3-20261230-14/plan.json)|10|94|21|9|0|
|[A3-20261230-15](SourceMetadata/recheck_517/A3-20261230-15/plan.json)|10|78|22|1|0|
