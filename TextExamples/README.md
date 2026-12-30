# TextExamples — 都道府県別記載例

全国の埋蔵文化財包蔵地照会に関する記載例を構造化した資料データ。本ディレクトリのJSONを記載文例の正本とする。分析手法・結果、類型・強度の判定は収録しない。データ管理方針と調査・分類手順は[ルートREADME](../README.md)を参照。

- 47都道府県のJSONファイル、計1,741区市町村（東京都62区市町村、島嶼部9町村を含む）。
- 政令指定都市は市単位。自治体コードは5桁の文字列、都道府県コードは2桁の文字列（先頭ゼロを保持）。
- ファイル名は `NN_Prefecture.json`。ファイルと自治体配列はコード昇順。地域ブロックは総務省地域別表章ガイドライン類型Ⅰによる原資料の区分を保持。
- UTF-8、BOMなし。スキーマ版 `1.1`。空欄は `null` または空配列。原文の省略記号、表記、改行境界（段落単位）、原資料の順序を保持。

`municipality_code` は他のCSVデータ群の5桁 `uid` と一致する。都道府県レベルの記録は2桁の `prefecture_code` に `000` を付したUIDで結合する。出典の正規化明細は[SourceMetadata](../SourceMetadata/README.md)、行政属性は[AdminMetadata](../AdminMetadata/README.md)、判定・集計は[Analysis](../Analysis/README.md)を参照する。

## 構造

| キー | 意味 |
|---|---|
| `schema_version` | JSON構造の版 |
| `prefecture_code`, `prefecture_name`, `region_block` | 都道府県と地域ブロック |
| `source_title`, `export_date` | 収録資料群の名称と構造化・出力日 |
| `prefecture_retrieved_date` | 都道府県レベルの資料の取得日（YYYY-MM-DD、未記録はnull） |
| `prefecture_materials` | 都道府県レベルの資料名・短い原文抜粋・要約・注記・リンク。47都道府県を収録（照会文未確認の関連資料を含む） |
| `section_notes` | 都道府県内の補足注記（`before_municipality_code` で挿入位置を指定） |
| `municipality_count`, `municipalities` | 市区町村件数とレコード配列 |

各 `municipalities[]` には、`municipality_code`・`municipality_name`・`municipality_type`・`retrieved_date`・`heading_text`・`heading_status`・`heading_links`・`source_catalog`・`paragraphs` を格納する。 `heading_status` は原資料に明記された「照会文未確認」の表示を保持するもので、`null` は照会文の確認済みを意味しない。 `source_catalog` は自治体コードにより対応付けた既収集出典URL、追加確認URL、資料の確認区分（`collected_url`, `additional_check_url`, `source_status`）。個別の段落との対応が明示されていない場合、URLを段落に自動割当しない。

### 日付と確認状態の凡例（スキーマ版1.1）

| フィールド | 読み方 |
| --- | --- |
| `retrieved_date`, `prefecture_retrieved_date` | 市区町村・都道府県単位の取得記録日。YYYY-MM-DD、未記録は null。既存資料では探索日・索引確認日を含む |
| `export_date` | 構造化したデータの出力日 |
| `source_catalog.source_status` | 資料の確認状態。「PDF本文確認・照会文あり」は該否照会の記載を確認。「PDF本文確認・関連記載のみ」は関連情報のみを確認 |
| `paragraphs` | `kind` が `excerpt` の要素がなければ原文未抽出。抜粋には関連記載も含む |

再検索で主資料を差し替えた場合、`collected_url` と `source_status` は現在の主資料と確認状況を表す。`heading_status` は初回表示を保持する。案内未特定の場合は取得日・URLを `null`、段落を空配列とし、試行日は [検索記録](../SourceMetadata/search_review.csv) に残す。

個々の資料の取得方法・取得日は [source_roles.csv](../SourceMetadata/source_roles.csv) の `acquisition_method` と `acquisition_date` を参照する。JSONの自治体単位の日付から個別の取得日は推定しない。PDFの抜粋では行の折返しをつなぎ、表のセル境界を縦線で示す場合がある。抜粋リンクのページ番号はPDF通しページを指す。

「PDF自動抽出・該当抜粋なし」は抽出テキストで対象箇所を特定できなかった状態。画像や図表を含む資料全体の不記載を示さない。自動取得未完了の場合、JSONは従前の状態を保持し、取得の試行を出典役割表に記録する。

### 段落の種類

| `kind` | 内容 |
|---|---|
| `excerpt` | 収集した記載例・資料抜粋 |
| `prefecture_summary` | 都道府県レベルの資料記載の要約（原文引用とは区別） |
| `source_title` | 原資料にリンクを付した資料名・出典 |
| `source_type` | 資料種別 |
| `subheading` | 原資料の記載例内の見出し |
| `note` | 調査注記・適用範囲・補足 |

各段落の本文は `text`。収録資料にハイパーリンクがある場合は `links`（`text`, `url` の配列）で保持する。市区町村見出しのリンクは `heading_links`。ページ名のリンクや見出しから出典を追跡できる。抽出区分は文書の構造・表示に基づき、法的評価や照会要請の類型を示さない。

## 原資料の範囲・品質上の留保

地域区分は総務省「地域別表章に関するガイドライン」の別紙「地域ブロック区分の主な類型」類型Ⅰに準拠。参考①・②の細分割は用いない。ブロック内の都道府県および市区町村はコード昇順。原文抜粋・出典・資料種別を収録し、分析上の判読メモ・分類は資料データと分離する。照会文未確認は記載の不存在を意味しない。

- 収集された記載例には関連資料（所管・様式・開発指導要綱・検索抄録等）も含まれ、全件が照会要請の直接の原文ではない。
- 地図の掲載とサービスの稼働・掲載範囲を区別する。検索索引だけで確認した資料は、出典の確認状態と注記を参照する。

## 読み込み例（Python）

```python
import json
from pathlib import Path

for path in sorted(Path("TextExamples").glob("[0-9][0-9]_*.json")):
    prefecture = json.loads(path.read_text(encoding="utf-8"))
    for municipality in prefecture["municipalities"]:
        text = "\n".join(
            p["text"] for p in municipality["paragraphs"]
            if p["kind"] == "excerpt"
        )
        if text:
            print(municipality["municipality_code"], text)
```

## 出典と権利

自治体等の原文記載例は個々の出典に帰属する。このリポジトリのライセンスを第三者の原文抜粋に自動的に適用するものではない。利用時は出典を保持し、必要に応じて個々の利用条件を確認する。

### 未収録自治体への原文追加

既存の主資料があるときは追加確認URL、ないときは主資料URLに採録先を設定する。各 excerpt の links から採録資料を参照する。heading_status は初期の表示、source_catalog.source_status は収録状況。未収録の場合は既存の取得日・段落を保持し、確認日は観測表に記録する。

更新前の記録は revision.history または temporal_review.history に保存先を示す。抜粋の temporal_status は current（採用した現状）、historical（過去）、context（関連資料）に区別し、後二者を現状の分類から除く。無指定は時系列を個別に確認済みという意味を持たない。
