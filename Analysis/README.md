# Analysis — 判定・分析データ

[ルートREADME](../README.md)の分類定義・判定手順に従う。資料本文は[TextExamples](../TextExamples/README.md)、出典・観測情報は[SourceMetadata](../SourceMetadata/README.md)、行政属性は[AdminMetadata](../AdminMetadata/README.md)を正本とし、UIDまたはsource_idで参照する。分析結果は資料データとは独立して更新する。

## ファイル構成

| ファイル | データの単位・件数 |
| --- | --- |
| classification.csv | 1,788自治体ごとの代表判定、旧分類・留保を含む |
| classification_matrix.csv | 細分×強度の判定例、10細分 |
| prefecture_agreement.csv | 県内一致度H・県市町村一致度P、47都道府県 |
| designated_city_quadrants.csv | 政令指定市の四象限、20市 |
| classification_summary.csv | 既存の類型別集計、6区分 |
| subclass_strength_summary.csv | 既存の細分×代表強度集計、10細分 |
| agreement_summary.csv | H・Pの高／非高／保留、2行 |
| quadrant_summary.csv | 政令指定市の観測値／条件つき評価、2行 |
| sensitivity_analysis.csv | 閾値別の既存感度分析、4行 |
| historical/ | 初期分類の詳細・地域別集計・旧資料の解釈／設計・旧集計の残余セルと式 |

2026-12-28時点の分類集計は、市区町村1,732件（島嶼部9町村を除外）を対象とする。2026-12-29に資料行9件を追加したが、類型・強度は未判定であり、既存集計を再計算していない。都道府県47件は別の分析対象。政令指定市の扱い、欠測、判読条件による評価保留は元の集計値を保持する。新規分析や仮説検証は今回行っていない。

## classification.csv

| フィールド | 内容 |
| --- | --- |
| uid, analysis_id | 自治体UID、代表判定ID（UID-A0001）。将来の条件別判定を追加する場合は別IDを付す |
| class, subclass | 新大分類A〜D+U、新細分（複合細分表記を保持）。島嶼部9町村の未判定は空欄 |
| wording_strength | 0〜3またはNA（判定不能）。追加9町村の未判定は空欄 |
| subclass_strength_label | 既存の細分×代表強度ラベル。都道府県では元記録にないため空欄 |
| rationale_caveats, classification_process | 判定根拠・留保、判定工程または都道府県の判定区分 |
| legacy_class, legacy_strength, legacy_summary | 旧定義による判定・要旨。新定義のB/C、強度0等と混同しない |
| collected_source_id, additional_check_source_id | SourceMetadataのsource_idへの参照 |
| legacy_table, legacy_row | 移行時の表識別子・行位置 |

Uは必要な資料を確認できていないという分類であり、分類未実施とは区別する。NAは照会文言の強さを評価できない状態であって、0（選択・情報提供）とは異なる。複数条件の個別強度は再検証が必要。

## 比較・集計ファイル

- prefecture_agreement.csv：uid（都道府県）、prefecture_name、prefecture_class・prefecture_strength（県の細分・代表強度）、n_total_excluding_designated_cities（指定市除外分母）、n_a〜n_u（件数）、n_interpretable（A〜Cの判読数）、coverage_rate（判読率）、modal_class・modal_share_h（最頻類型・県内最頻比率H）、pair_agreement（ペア一致度）、within_h_observed・within_h_evaluation（県内一致度の観測判定・評価）、n_agree_with_prefecture・agreement_p（県との一致数・率P）、p_lower / p_upper、prefecture_municipality_observed・prefecture_municipality_evaluation（県市町村一致観測判定・評価）、n_designated_cities、prefecture_designated_city_agreement、quadrant_observed / quadrant_evaluation、h_lower / h_upper、class_and_strength_agreement、caveats。比率は0〜1の既存値。
- designated_city_quadrants.csv：UID（政令指定市）とprefecture_uid、都道府県名・指定市名、city_class・city_strength、prefecture_class・prefecture_strength、prefecture_municipality_agreement_p、municipality_coverage_rate、prefecture_municipality_observed・prefecture_municipality_evaluation、prefecture_city_agreement、quadrant_observed・quadrant_evaluation、prefecture_modal_class、city_modal_class_agreement、rationale_and_source（根拠・追加確認URLの元記録）。
- classification_matrix.csv：subclass、definition、strength_3〜strength_0、strength_na。判定用の模式例であり件数ではない。
- 各summary.csvは既存の対応する集計ブロックを長方形のCSVへ分離したもの。scope / metric / subclass（対象）、definition（集計定義）、各n_*（件数）、coverage_rate、caveats、strength_*（強度別件数）等。sensitivity_analysis.csvのthresholdは高判定の閾値（0〜1）、h_* / p_*は評価件数。

## historical/

| ファイル | 内容 |
| --- | --- |
| legacy_classification_details.csv | 自治体別旧分類、旧強度、要請・事業者／行政の判断範囲、要旨、留保 |
| national_prefecture_comparison.csv | 旧47都道府県比較の集計部分と全体・地域集計行（UID空欄） |
| tokyo_summary.csv, capital_7_summary.csv | 初期の東京都・首都圏7県集計 |
| legal_and_policy_notes.csv, legal_note_links.csv | 法令・県方針の解釈、評価、調査設計と関連リンク。資料の出典レコードはSourceMetadata/reference_documents.csv |
| mixed_table_cells.csv | 複数の表が混在していた旧集計・判定方法・調査注記の値を legacy_table、legacy_row、legacy_column、value で保存。独立したCSVにした集計ブロックの原配置も一部重複保持 |
| formulas.csv | 旧集計表の970式を履歴として保存。旧セル参照を含む実行用でない記録。先頭の等号を外した式文字列（legacy_formula_expression） |

旧定義と新定義は異なる。履歴の集計結果を現在の分類の件数と混用しない。旧レイアウトの書式は移行せず、セルの値・式の文字列を台帳として保持する。資料への内部参照は本リポジトリ内の参照に置き換えた。

判定表・集計は将来の再調査・再計算に備えて独立にバージョン管理し、使用した資料コミットと判定基準を記録する。
