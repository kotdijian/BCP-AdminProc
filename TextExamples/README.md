# TextExamples — 都道府県別記載例

全国の埋蔵文化財包蔵地照会に関する記載例を2026-12-29時点で構造化した資料データ。本ディレクトリのJSONを記載文例の正本とする。分析手法・結果、類型・強度の判定は収録しない。データ管理方針と調査・分類手順は[ルートREADME](../README.md)を参照。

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

### 取得日（スキーマ版1.1）

- 自治体レコードの `retrieved_date` はYYYY-MM-DD形式の文字列、未記録の場合はnull。都道府県資料の取得日はファイル直下の `prefecture_retrieved_date` に記録する。時刻は収録しない。
- 既存データは [SourceMetadata/observations.csv](../SourceMetadata/observations.csv) の `checked_on` を自治体UIDで照合して転記した。市区町村は `municipality_code` とUIDを直接結合し、都道府県は `prefecture_code` に `000` を付す。
- 初回移行時は2026-12-28の確認日1,732件、2026-12-29の確認日9件（計1,741市区町村）。都道府県47件については2026-12-29に公式資料を再確認し、同日を記録した。直接取得できない資料については検索索引本文の確認日とし、`source_type` と `note` およびSourceMetadataで直接取得不可を明示する。権限・部局等の別調査日で代用しない。
- 既存の確認日は自治体単位の収集・探索記録を取得日の代替として採用したものであり、個別資料・段落の実取得日や原文の確認済みを保証しない。`export_date` は構造化・出力日で、取得日とは区別する。

- [PDF再確認手順](../README.md#33-手動取得したpdfの再確認)により8件の `retrieved_date` を手動取得資料の確認日2026-12-29に更新した。更新後は12月28日1,724件、29日17件。初回の日付は観測表の `checked_on` に保持し、再確認日は `pdf_checked_on` と照合する。公開URLの再取得日は保証しない。
- 再確認分の `source_catalog.source_status` は当該PDFの確認状態。原文は折返しをつなぎ、表のセル境界は縦線で示す場合がある。抜粋リンクのページ番号はPDF通しページを指す。出典カタログは当初のURLを保持する。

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
- 市区町村は手動取得PDFの8件を再確認した。ほかの1,733件は従前の記録を保持した。都道府県については出典を再確認し、公的案内・行政基準・利用条件等を区別して抜粋・要約・注記を収録した。地図サービスは案内上の提供状況を記録し、稼働・全範囲の掲載を保証しない。
- 都道府県47件を収録（従来未収録の茨城、栃木、群馬、埼玉、千葉、東京、神奈川、山梨の8都県を追加）。うち主資料の本文を直接確認した43件、検索索引本文で確認した4件（東京、石川、岡山、沖縄）。一般的な事業者への照会要請を確認できない場合も、関連資料・限定的な案内とその留保を示す。
- 島嶼部9町村の類型・強度は未判定。陸部等1,732区市町村の既存の分析集計とは範囲を区別する。
- 市区町村コードと名称の照合：1,741件、重複0件、欠落0件。構造化時に元の段落本文とハイパーリンクの一致を検証済み。
- PDF再確認前の文字数：既収集の市区町村記載例本文92,635字。都道府県の更新後の短い抜粋1,067字、要約2,598字、計96,300字（改行・見出し・資料名・注記等を除く）。これは純粋な照会要請文だけの文字数ではない。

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
