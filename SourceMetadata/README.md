# SourceMetadata — 出典・観測データ

[ルートREADME](../README.md)の共通仕様に従う。記載文例は[TextExamples](../TextExamples/README.md)、行政属性は[AdminMetadata](../AdminMetadata/README.md)、照会類型等の判定は[Analysis](../Analysis/README.md)を参照する。

2026-12-29時点の既収集データを、自治体（47都道府県・1,741市区町村）単位に対応付けた。未確認の探索先や機械抽出の候補も含み、全URL・全項目を原本確認済みと意味しない。

## ファイル

| ファイル | 単位・件数 | キー |
| --- | --- | --- |
| `sources.csv` | 自治体内で重複しないURL、7,475件 | `source_id` |
| `source_roles.csv` | 出典URLの役割・記録時の属性、9,872件 | `uid`, `source_id`, `source_role`, `legacy_table`, `legacy_row` の組合せ（同一行がある場合は元の記録を保持） |
| `observations.csv` | 自治体別に収集した地図・手段等、1,788件 | `uid` |
| `reference_documents.csv` | 法令・通知・都県の関連資料の資料別記録、20件 | `reference_id` |
| `reference_links.csv` | 上記資料のリンク、28件 | `reference_id`, `link_role` |

`uid` は5桁の文字列、`source_id` は初期移行時に自治体別に付番したUID-S0001形式。追加時は既存のIDを変更しない。URLを他自治体が参照する場合は自治体別に記録する。1自治体内の同じURLには1つのsource_idを割り当て、複数の役割・確認状況はsource_rolesに分ける。既存URLは元の記載（ページアンカー等を含む）を保持する。2026-12-29に都道府県47件の主資料・補足資料を再確認し、市区町村のPDF再確認は下記の別工程で記録した。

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
| source_role | primary（主資料・探索先）、map_or_map_entry（地図・地図入口）、related / related_2 / related_3（関連資料）、prefecture_reference / prefecture_reference_2（都道府県資料）、prefecture_map（都道府県図）、map_supplement（地図補足）、collected_in_reclassification（再分類に使用した既収集URL）、additional_check（追加確認URL）、article93_evidence（93条権限根拠）、department_evidence（担当部局所属根拠）、prefecture_recheck（都道府県の再確認主資料）、prefecture_recheck_support（同補足資料） |
| source_title | 資料名（元の役割に対応する情報のみ） |
| verification_status | その役割の資料確認区分（未記録なら空欄） |
| checked_on | 当該記録の確認日。別段階の日付を補完しない |
| legacy_table, legacy_row | 移行前の論理的な表識別子・行番号。参照に必要な外部ファイルはなく、追跡用の記録。再確認時の新規明細では空欄 |

複数の根拠URLが改行で並んでいた場合は個別URLに分割した。権限・所属情報の根拠は、UIDで抽出し各roleからsources.csvを結合する。

### observations.csv

| フィールド | 内容 |
| --- | --- |
| uid | 自治体UID |
| primary_source_id, collected_source_id, additional_check_source_id | 主資料、再分類時の既収集出典、追加確認出典。source_idへの外部キー |
| primary_title, material_type | 主資料名、資料区分 |
| original_source_status, reclassification_source_status | 初期収集（都道府県は2026-12-29再確認時の主資料）・再分類時の確認区分 |
| checked_on | 初期収集時の確認日。都道府県は2026-12-29の再確認日（検索索引本文の確認を含む）。日付未記録なら空欄 |
| map_availability_observed, online_map_annotation, map_link_type | 遺跡地図の提供・オンライン図の記載・リンク種別。候補・未確認も含む |
| contact_location_candidate | 担当部署・場所の初期収集値（候補含む） |
| online_form, email, fax, phone, counter | 照会手段の初期判読値。○＝受付明示、△＝条件付、×＝不可等、—＝未確認。空欄は未記録。受付と回答、地図閲覧と個別照会の区別は根拠資料を再確認する |
| original_excerpt, reclassification_excerpt, map_excerpt, method_excerpt | 既収集の抜粋・根拠記載。収集時の記録を保持するためTextExamplesと一部重複する。原文の正本はTextExamples、既存の抜粋欄は追跡用。検索抄録・暫定抽出も含む |
| original_caveats | 初期収集の条件・留保（都道府県は今回の再確認の条件・留保）。旧判定に付随する記述を含む場合がある |
| prefecture_information_provision_reclassified | 都道府県の再分類時に保持された情報提供範囲 |
| prefecture_label_original | 初期収集の都道府県名欄（対象表にない場合は空欄） |
| legacy_table, legacy_row | 収集時の表識別子と行番号 |

地図公開の有無・手段を確定値に変換していない。都道府県の再確認では `primary_source_id`、資料名・資料種別・確認状態・確認日・地図提供の観測・抜粋・留保を更新した。過去の出典IDと役割明細、再分類時の各フィールドは保持し、都道府県の新規確認は `prefecture_recheck` / `prefecture_recheck_support` に記録する。主資料への直接アクセスが不可の場合は検索索引本文の確認と明記し、確認日は直接取得日を保証しない。オンライン地図の記載は資料上の案内に基づくもので、地図サービスの実稼働や包蔵地網羅性を確認したことを意味しない。この都道府県の確認工程では市区町村レコードは変更していない。原文要旨に基づく事業者と行政の判断範囲等は歴史的な判定データとしてAnalysis/historicalに分離した。

### reference_documents.csv / reference_links.csv

reference_documentsはreference_id、uid（全国資料は空欄）、issuer_or_material（発出主体・資料名）、section_or_title（条項・資料箇所）、collected_summary（収集時の要約）、legacy_table、legacy_rowを収録する。reference_linksはreference_id、uid、link_role（primary / related）、url_or_repository_path、legacy_table、legacy_rowを収録する。資料の解釈・評価はAnalysis/historical/legal_and_policy_notes.csvに分離した。個別のURLを根拠として使う際は原典の現行性を確認する。

## 市区町村PDFの再確認と変更履歴（2026-12-29）

初回は8自治体の手動取得PDFを確認した。観測表の `primary_source_id` を出典の役割表の `source_id` と照合し、同じUIDの `municipality_pdf_recheck` 行を参照する。既存の `primary` 行、初期収集・再分類時の列と確認日は履歴として保持した。URLに変更がないため `sources.csv` の追加・再採番はない。

| ファイル | 列・値 | 記録内容 |
|---|---|---|
| observations.csv | pdf_checked_on, pdf_pages | PDFの再確認日とPDF通しページ。範囲はハイフン、複数箇所はカンマ区切り |
| observations.csv | pdf_title, pdf_material_type, pdf_verification_status | 再確認した資料名、資料種別、当該PDFの確認状態。未実施は空欄 |
| source_roles.csv | source_role = municipality_pdf_recheck | 既存出典に対して追加したPDF再確認明細。資料名・状態・日付は source_title, verification_status, checked_on に記録 |
| 両表 | change_flag, change_description | 今回の追加・修正行は1と変更内容、従来のままの行は0と空欄。確認成否・判定とは独立 |

観測表の修正8行、役割表の追加8行は同じ8自治体に対応する。PDFの状態は「PDF本文確認・照会文あり」または「PDF本文確認・関連記載のみ」。後者も閲覧済み。照会範囲と文言強度は記録しない。以前の版との差はコミット履歴を参照。

## 結合例

```python
import pandas as pd
sources = pd.read_csv("SourceMetadata/sources.csv", dtype=str, keep_default_na=False)
roles = pd.read_csv("SourceMetadata/source_roles.csv", dtype=str, keep_default_na=False)
evidence = roles.merge(sources, on=["uid", "source_id"], validate="many_to_one")
print(evidence.loc[(evidence.uid == "01100") & (evidence.source_role == "article93_evidence")])
```

自治体コード順、URL重複の排除、全出典IDの参照整合性を検証済み。
