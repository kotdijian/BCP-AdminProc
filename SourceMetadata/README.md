# SourceMetadata — 出典・観測データ

[ルートREADME](../README.md)の共通仕様に従う。記載文例は[TextExamples](../TextExamples/README.md)、行政属性は[AdminMetadata](../AdminMetadata/README.md)、照会類型等の判定は[Analysis](../Analysis/README.md)を参照する。

収集データを、自治体（47都道府県・1,741市区町村）単位に対応付けた。未確認の探索先や機械抽出の候補も含み、全URL・全項目を原本確認済みと意味しない。

## ファイル

| ファイル | 単位・件数 | キー |
| --- | --- | --- |
| `sources.csv` | 出典ID 7,518件（URL登録7,502件、廃止16件） | `source_id` |
| `source_roles.csv` | 出典URLの役割・記録時の属性、10,024件 | `uid`, `source_id`, `source_role`, `legacy_table`, `legacy_row` の組合せ（同一行がある場合は元の記録を保持） |
| `observations.csv` | 自治体別に収集した地図・手段等、1,788件 | `uid` |
| `search_queries.csv` | 実行した検索式（0件を含む） | `query_id` |
| `search_results.csv` | 検索結果の返却順 | `query_id`, `rank` |
| `search_review.csv` | 再検索の根拠・手動での探索経路 | `uid`, `query_id`, `rank` |
| `reference_documents.csv` | 法令・通知・都県の関連資料の資料別記録、20件 | `reference_id` |
| `reference_links.csv` | 上記資料のリンク、28件 | `reference_id`, `link_role` |

`uid` は5桁の文字列、`source_id` は初期移行時に自治体別に付番したUID-S0001形式。追加時は既存のIDを変更しない。URLを他自治体が参照する場合は自治体別に記録する。1自治体内の同じURLには1つのsource_idを割り当て、複数の役割・確認状況はsource_rolesに分ける。既存URLは元の記載（ページアンカー等を含む）を保持する。

## フィールド

### sources.csv

| フィールド | 内容 |
| --- | --- |
| uid | 自治体UID |
| source_id | 出典識別子 |
| url | 出典・探索先URL（個別リンク） |

### source_roles.csv

| フィールド | 内容 |
| --- | --- |
| uid, source_id | 自治体UID、出典カタログへの外部キー |
| source_role | retired（廃止ID）、primary（主資料・探索先）、map_or_map_entry（地図・地図入口）、related / related_2 / related_3（関連資料）、prefecture_reference / prefecture_reference_2（都道府県資料）、prefecture_map（都道府県図）、map_supplement（地図補足）、collected_in_reclassification（再分類に使用した既収集URL）、additional_check（追加確認URL）、article93_evidence（93条権限根拠）、department_evidence（担当部局所属根拠）、prefecture_recheck（都道府県の再確認主資料）、prefecture_recheck_support（同補足資料）、municipality_pdf_recheck（市区町村PDFの再確認）、municipality_pdf_attempt（自動取得未完了） |
| source_title | 資料名（元の役割に対応する情報のみ） |
| verification_status | その役割の資料確認区分（未記録なら空欄） |
| checked_on | 当該記録の確認日。別段階の日付を補完しない |
| legacy_table, legacy_row | 移行前の論理的な表識別子・行番号。参照に必要な外部ファイルはなく、追跡用の記録。再確認時の新規明細では空欄 |
| change_flag | 1＝追加・修正の記録あり、0＝記録なし |
| change_description | 初回の抽出状態、再確認の方法・対象ページ、追加または修正した内容 |
| acquisition_method | manual＝人が取得した資料、automatic＝プログラムで自動取得した資料、unknown＝取得方法不明 |
| acquisition_date | 調査用に資料を入手した日（YYYY-MM-DD）。提供資料は受領日。取得日不明は空欄 |

取得方法は明細ごとに記録する。本文の抽出方法や目視確認の有無とは区別する。`checked_on` は内容や探索先を確認した日であり、取得日の代用にはしない。取得方法が不明な既存行への既定値の設定は、資料内容の変更に含めない。

複数の根拠URLが改行で並んでいた場合は個別URLに分割した。権限・所属情報の根拠は、UIDで抽出し各roleからsources.csvを結合する。

### observations.csv

| フィールド | 内容 |
| --- | --- |
| uid | 自治体UID |
| primary_source_id, collected_source_id, additional_check_source_id | 主資料、再分類時の既収集出典、追加確認出典。source_idへの外部キー |
| primary_title, material_type | 主資料名、資料区分 |
| original_source_status, reclassification_source_status | 初期収集（都道府県は再確認時の主資料）・再分類時の確認区分 |
| checked_on | 初期収集時の確認日。都道府県は再確認日（検索索引本文の確認を含む）。日付未記録なら空欄 |
| map_availability_observed, online_map_annotation, map_link_type | 遺跡地図の提供・オンライン図の記載・リンク種別。候補・未確認も含む |
| contact_location_candidate | 担当部署・場所の初期収集値（候補含む） |
| online_form, email, fax, phone, counter | 照会手段の初期判読値。○＝受付明示、△＝条件付、×＝不可等、—＝未確認。空欄は未記録。受付と回答、地図閲覧と個別照会の区別は根拠資料を再確認する |
| original_excerpt, reclassification_excerpt, map_excerpt, method_excerpt | 既収集の抜粋・根拠記載。収集時の記録を保持するためTextExamplesと一部重複する。原文の正本はTextExamples、既存の抜粋欄は追跡用。検索抄録・暫定抽出も含む |
| original_caveats | 初期収集の条件・留保（都道府県は再確認の条件・留保）。旧判定に付随する記述を含む場合がある |
| prefecture_information_provision_reclassified | 都道府県の再分類時に保持された情報提供範囲 |
| prefecture_label_original | 初期収集の都道府県名欄（対象表にない場合は空欄） |
| legacy_table, legacy_row | 収集時の表識別子と行番号 |

オンライン地図の提供記載だけでは、稼働状況や掲載範囲を確認できない。都道府県の主資料・補足資料の確認状態は `prefecture_recheck` と `prefecture_recheck_support` を参照する。

### reference_documents.csv / reference_links.csv

reference_documentsはreference_id、uid（全国資料は空欄）、issuer_or_material（発出主体・資料名）、section_or_title（条項・資料箇所）、collected_summary（収集時の要約）、legacy_table、legacy_rowを収録する。reference_linksはreference_id、uid、link_role（primary / related）、url_or_repository_path、legacy_table、legacy_rowを収録する。資料の解釈・評価はAnalysis/historical/legal_and_policy_notes.csvに分離した。個別のURLを根拠として使う際は原典の現行性を確認する。

## PDF再確認欄の凡例

観測表の `uid, primary_source_id` と役割表の `uid, source_id` を照合する。現在の主資料は `primary`、市区町村のPDF再確認は `municipality_pdf_recheck` を選ぶ。

| observations.csv の列 | 内容 |
| --- | --- |
| pdf_checked_on, pdf_pages | 確認日とPDF通しページ。範囲はハイフン、複数箇所はカンマで区切る |
| pdf_title, pdf_material_type | PDFで確認した資料名・種別 |
| pdf_verification_status | 「PDF本文確認・照会文あり」「PDF本文確認・関連記載のみ」。空欄は再確認の記録なし |
| change_flag, change_description | 追加・修正の記録の有無（1／0）と具体的な変更内容 |

「原文未抽出」は初回JSONに `excerpt` がない状態。「関連記載のみ」は抜粋があるが該否の個別照会を呼びかける文を確認できない状態。いずれも資料の取得失敗や自治体全体の照会不要を示さない。

### 自動取得結果の読み方

- `municipality_pdf_recheck` で `acquisition_method=automatic` の場合、PDFファイルまたは公式PDFの抽出全文を入手した。別経路の全文取得やOCRの併用は `change_description` に記録する。
- 「PDF自動抽出・該当抜粋なし」は収録対象を抽出テキスト中で特定できなかった状態。全ページの目視確認を意味しない。抜粋位置のない場合は `pdf_pages` を空欄とする。表題を確認できない場合は観測表の `pdf_title` を空欄とし、役割表では登録時の見出しを保持する。
- `municipality_pdf_attempt` は自動取得を試みた記録。取得方法は試行した方法、`checked_on` は試行日、`acquisition_date` は空欄。手動取得対象を抽出する際は、同一の出典IDで以後に取得済みの明細がないか確認する。
- 初回の分類は入力コミットの `Analysis/classification.csv` とUIDで照合する。確認状態から分類を推定しない。

## 検索記録の読み方

1. 自治体名・公式ドメインと包蔵地、開発、照会等を組み合わせ、庁内の担当課、建築規制、教育委員会、外部の資料館等へ検索を広げる。検索ごとに search_queries に実行時刻（JST）、サービス、入力文字列、返却上限、トークン上限、返却数を記録する。検索結果は索引の更新で変わる。
2. search_results の rank は各検索で返された順（1始まり）。表題は検索表示の先頭最大120字を整形したもので、正式名とは限らない。use は採録経路との関係を示す。経路外の結果は本文確認を保証しない。除外済みの旧候補が再出した場合は順位のみ残し表題・URLを空欄にする。重複を含む。直接GETを行った行では HTTP 応答と試行時刻を記す。空欄は当該経路の直接取得記録なし。
3. search_review の query_id と rank で起点を引く。search_hit_url は検索結果、entry_url は判明した掲載元、source_url は採録本文。未特定時は起点を探索例として残し、出典欄は空欄にする。direct_http と tested_at_jst は採録本文、未特定なら探索例への直接GET（リダイレクト追跡後）。sha256 は200応答のバイト列の照合用。検索サービスで読めた本文と直接取得の結果が異なることがある。
4. 404等では掲載元から表題・節名・PDF通し頁を照合し、元の query を再実行する。manual_query_suggestion は手動用の追加案で、manual_route に探索手順を記す。発行元と適用条件を照合してから採録する。資料未特定は照会不要を意味しない。

finding は資料に書かれた内容の要約。分類は更新しない。再検索分の checked_on は再確認日、担当・方法・地図欄は再確認で補足した観測値を含む。PDF欄には確認した内容の種別も記録する。初回の区分や抜粋欄と現在の主資料を区別する。元の判定が参照する廃止IDは再利用せず、sources のURLを空欄とし、役割は retired のみとする。現在の主資料が未特定なら primary_source_id も空欄とする。

## 結合例

```python
import pandas as pd
sources = pd.read_csv("SourceMetadata/sources.csv", dtype=str, keep_default_na=False)
roles = pd.read_csv("SourceMetadata/source_roles.csv", dtype=str, keep_default_na=False)
evidence = roles.merge(sources, on=["uid", "source_id"], validate="many_to_one")
print(evidence.loc[(evidence.uid == "01100") & (evidence.source_role == "article93_evidence")])
```

自治体コード順、URL重複の排除、全出典IDの参照整合性を検証済み。

## 未収録自治体の再調査

recheck_452/ は基準版を固定した調査回の記録。既存の search_*.csv は別の調査回で、対象UIDは重複しない。

| ファイル | 単位と参照方法 |
|---|---|
| summary.csv | uidごとの起点、初回・再試行後の応答、検索数、延べ結果数、取得試行数、採録・未収録理由、次の確認案。selected_key から fetches、source_id から sources に結合 |
| queries.csv | query_id ごとの実行式・JST日時・返却件数・エラー。0件も保持 |
| results.csv | query_id と rank が返却順。表題は検索表示を短縮したもので正式名とは限らない。terms は検索要旨の出現語。fetch_key が空のものは同一UID・URLでの直接取得記録なし |
| fetches.csv | key ごとの取得記録。route は登録、検索ID#返却順、リンク、再試行、検索サービス。parent はリンク元URLまたは先行試行キー。http と curl_exit、最終URL、転送数、MIME、バイト数、取得ハッシュ、文字数、OCR対象頁、抽出語を区別。別経路で不明な値は空欄 |
| reviewed.json | 採録した原文と位置情報、留保を持つ再生成用の確定記録。原文の配布先は TextExamples |

summary の usable はHTML・PDF抽出80文字以上またはOCRページのある試行数。term_hits はそのうち対象語の出現があった試行数。対象語は埋蔵文化財、包蔵地、遺跡地図、遺跡分布図、遺跡の有無、有無照会、埋文。いずれも延べ数。failed_or_other は本文抽出成功・OCR・別経路本文確認以外の試行数。候補が複数ある場合は採録、対象語検出、抽出範囲で未検出、取得対象なし、短文等、取得失敗の順で代表状態を記録する。不採録には個別案件・実績のみの記載や要精査の候補を含む。未検出を記載不存在と解釈しない。

再調査では observations.checked_on に確認日、change_flag と change_description に更新内容を記録する。初回の区分は維持する。採録した資料に対応する source_roles の primary または additional_check に取得方法・日付を記録し、失敗した試行は fetches に残す。PDF欄は採録したPDFの位置と内容を示す。
