# 全国調査の再開地点

2026-12-30 JST ｜ 資料収集・整備 ｜ A2-20261230-21 完了

最新入力版 [dfe2e0c](https://github.com/kotdijian/BCP-AdminProc/commit/dfe2e0c9f549b35ea3c8636609ad9513b522f4e5)。再開時は最新mainを確認。全国1,788自治体中、原文あり1,339（都道府県47、市区町村1,292）、なし449。該否照会の要請の判定は保留。

[TASKS.csv](TASKS.csv) は開始時の517件を固定。done 298（collected 68、no_excerpt 230）、pending 219。自動未着手166（A1 0、A2 0、A3 153、A4 10、A5 3）、個別精査18（M1 8、M2 10）、ユーザー35（M3 10、M4 25）。

## 次の一手

A3の未着手先頭10件。未取得の案内、添付資料、様式を別語で探索。 [手順](scripts/README.md) 参照。M1・M2は別バッチ。M3・M4は元表P・Q列をUIDで照合。未入力は保留。既収録分の取得方法再点検・再分類・比較分析は保留。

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

|計画|対象|元資料テキスト取得|検索結果|検索0件の自治体|代替本文取得|採録自治体|
|---|---:|---:|---:|---:|---:|---:|
|[A2-20261230-01](SourceMetadata/recheck_517/A2-20261230-01/plan.json)|10|10|11|4|1|1|
|[A2-20261230-02](SourceMetadata/recheck_517/A2-20261230-02/plan.json)|10|10|12|6|6|2|
|[A2-20261230-03](SourceMetadata/recheck_517/A2-20261230-03/plan.json)|10|9|19|2|6|1|
|[A2-20261230-04](SourceMetadata/recheck_517/A2-20261230-04/plan.json)|10|9|7|5|4|2|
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
