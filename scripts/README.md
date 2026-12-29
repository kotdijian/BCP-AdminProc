# 原文未収録自治体の再調査

## 調査単位

基準版は `9108f492a809e5ab596ab71824dcd5975084fd39`。JSONの市区町村レコードに空白以外の excerpt がなく、基準版の municipality_pdf_recheck と search_review.csv のUIDの和集合に含まれないものが対象。分類表は照合検査にのみ使う。

## 保存記録からの再現

Python 3.11以上と beautifulsoup4（実行時4.15.0）を使う。更新済みのリポジトリ直下で以下を実行する。基準コミットを含む履歴が必要。最初のコマンドは現在の出力を検査し、以降は一時ディレクトリで基準版から再生成する。

```bash
python scripts/verify452.py
base=9108f492a809e5ab596ab71824dcd5975084fd39
tmp=$(mktemp -d)
git archive "$base" | tar -x -C "$tmp"
cp -R scripts "$tmp/"
cp -R SourceMetadata/recheck_452 "$tmp/SourceMetadata/"
(cd "$tmp" && python scripts/apply452.py)
diff -qr TextExamples "$tmp/TextExamples"
for f in observations.csv sources.csv source_roles.csv recheck_452/summary.csv
do
    cmp "SourceMetadata/$f" "$tmp/SourceMetadata/$f"
done
```

apply452.py は基準版専用。既存の出典IDを保持し、同じ自治体の同じURLを再利用する。既存主資料がある場合は追加確認先、未登録なら主資料に採録し、JSONの抜粋から採録URLへリンクする。既存の heading_status と観測表の初期区分・原抜粋欄を保持する。未収録時は調査状況のみ更新する。再生成は今回の採録判断を固定する。検索順位や資料の公開状態は変化し得る。

## 新たに検索・取得する場合

別の空の作業ディレクトリへ基準版と scripts を上記同様に展開する。curl、Poppler（pdftotext、pdftoppm）、Tesseract と jpn 学習データを用意する。実行ごとにキャッシュを分ける。Python の最適化オプションは検査を無効にするので使わない。

```bash
python scripts/collect452.py prepare
python scripts/collect452_search.py > requests.jsonl
python scripts/collect452.py original
```

requests.jsonl は1行1検索。q は登録ドメイン内の照会・工事、q2 は地域名による横断探索、q3 は包蔵地と工事等、q5 はPDFを除外した検索。初期URLなしの場合、q と q3 で自治体名や教育委員会を探索し、q4 と q5 にはUID別の候補ドメインを使う。候補ドメインの正当性は採録前に確認する。

今回の検索は ChatGPT Web検索（system2_search_query）を外部実行環境から呼び出した。1検索あたり上限5結果、1,600トークン。外部検索の呼出しには接続環境が必要。Pythonのみで同じ検索サービスへ接続できることは想定していない。Python の検索アダプターは、利用できる検索コマンドを引数にとる。下記の SEARCH_COMMAND は利用環境のコマンドのパス。標準入力は requests.jsonl の1行、標準出力は返却順の `{"hits":[{"title":"検索時の表題","url":"https://example.org/","terms":["埋蔵文化財"]}]}`。0件は空配列。サービス変更時は別の調査回としてプロバイダー名・設定を記録する。

```bash
python scripts/collect452_search.py "$SEARCH_COMMAND"
python scripts/collect452.py search
python scripts/collect452.py supplement
python scripts/collect452.py expand
python scripts/collect452.py links
python scripts/collect452.py retry
python scripts/collect452.py ocr
python scripts/review452.py
python scripts/audit452.py index
```

- 検索時の要旨から包蔵地、埋蔵文化財、照会、土木工事、事前相談、事前協議、遺跡地図、お問い合わせ、発掘届、有無、該当、開発行為、試掘、工事着手、文化財保護法、確認申請、教育委員会、分布図の出現語を重複なしで記録した。本文の引用には使わない。
- 登録URLは全件試行。検索結果は同一自治体ドメインに限定し、表題・出現語・形式で優先し、基本探索は上位3 URLまで。補足検索はHTML優先で2 URLまで。強い関連語を含む残りの候補を追加。リンク追跡は同一ホストの関連リンクを各ページ最大5件、原則1階層。検索は段階的に実施したため、全検索を一括投入すると候補順は変わり得る。今回の実行範囲は fetches.csv に従う。
- 取得は最大25,000,000バイト、転送5回、22秒。タイムアウト、転送上限、503はCookie処理を有効にして45秒で再試行。HTMLは主なナビゲーション等を除いて文字化し、PDFは先頭バイトから判別する。PDFの文字が抽出できない場合は検索結果のページ指定から先頭3箇所まで、指定がなければ1頁をOCR。画像・全頁の網羅的な確認はしていない。
- 検索サービスから別途本文を開いた場合は .cache452/alternative.json に元の取得キー先頭10文字、URL、JST時刻、結果をキー key、url、t、status の配列として記録する。今回の補完経路は固定している。別の調査回ではIDの重複がないようにする。
- review452.py は周辺文の確認用に .cache452/review.json を作る。原文の採録は公式性、自治体名、適用条件、本文と出典の対応を個別に確認して決める。該否の確認方法、相談、地図への案内、窓口、確認書類、対象条件を伴う手続等を含む。件数・実績や施設紹介だけの記載、個別物件の説明、様式のみ等は原則除外する。古い資料や特定分野の資料は使用範囲に留意する。
- reviewed.json は確認した uid、取得 key、項目 topic、表題 title、PDF通し頁 page、原文配列 quotes、留保 note のリスト。空白・改行を整え、表・多段組は該当セルや段ごとに読む。再取得時は旧版の採録判断を自動流用しない。確認後に同じ形式で保存し、apply452.py を実行する。採録判断や生成物を確定する前に差分を確認する。
- .cache452 以下の資料本体、スクリーンショット、未選別テキスト等は公開対象外。取得ログのハッシュは取得したバイト列の比較用。

検索コマンドは、同サービスのテキストブロックを改行で結合した JSON の text フィールドでも受け渡せる。collect452_search.py の parse_search_text が順位・表題・URL・出現語を抽出する。今回のサービス呼出しと検索結果の一次整形は接続環境側で行い、同じ整形処理を Python に移した。サービス固有の認証・接続設定は同梱していない。

## 517自治体の追跡（Python 3.11、標準ライブラリ）

新規A1では作業開始時のmainで以下を実行する。IDは未使用のものに変更。plan は対象と検索案を固定するだけで検索しない。実行前に公式ドメインを点検する。他区分は区分別の検索・取得方針を別途設計する。

```sh
batch=A1-20261229-02
python scripts/recheck517.py plan "$batch" --group A1 --limit 10 --base "$(git rev-parse HEAD)"
python scripts/recheck517.py queue "$batch"
```

queue の各式を外部の web.run system2_search_query（初回 n_results=5、n_tokens=3500）で実行し、関連資料を open で確認する。接続環境側で結果を整形し、文脈と採否を人またはAIが確認する。初回は検索結果の参照から本文を開いた。帯広市はURL指定で失敗後に検索結果経由で成功。図版のスクリーンショット取得は失敗したため、図内情報を採録せず、テキストのみを使用した。

[記録例](../SourceMetadata/recheck_517/A1-20261229-01/01207.json) と同じ構造で1自治体1行のJSONLを作る。time はJST、count は返却件数（ページ違いを含む）、title は検索表示見出しの一部で正式名とは限らない。views の rank は hits の順位。content_type はサービス表示、HTTP応答・転送先・原本ハッシュ・OCR範囲など取得不能値は null。status は ok、zero、error。失敗は確定前に再試行し、確認できない場合は保留し次のバッチで扱う。decision.rank は採録時のみ。quote は改行整形済みの本文、note は判断と適用範囲。未採録なら note のみ。原本キャッシュを公開しない。

```sh
python scripts/recheck517.py record "$batch" < reviewed.jsonl
python scripts/recheck517.py queue "$batch"
python scripts/recheck517.py apply "$batch"
```

record はUIDごとに保存し、同一入力は無視、競合は停止。queue は未記録だけ返す。apply は全件確認後に実行。追加確認欄が既にある場合は停止する。作業用コピーで実行し、中断時は基準版に保存ログをコピーして再生成する。STATUS.md は検査後に手動で更新する。

### 初回の再生成と照合

初回反映直後の版で以下を実行する。後続バッチがある場合は対象バッチ反映時の版を使う。検索を再実行せず保存ログから再生成する。

```sh
set -e
batch=A1-20261229-01
base=$(mktemp -d)
out=$(mktemp -d)
git archive 1a3b67a046ed7d17ff7e7dc8a5e0b5cb54d2600c | tar -x -C "$base"
cp -R "$base/." "$out/"
cp -R SourceMetadata/recheck_517 "$out/SourceMetadata/"
script="$PWD/scripts/recheck517.py"
(cd "$out" && python "$script" apply "$batch")
python scripts/verify517.py "$base" "$batch"
for path in TASKS.csv TextExamples/01_Hokkaido.json SourceMetadata/{sources,source_roles,observations}.csv
do
  cmp "$path" "$out/$path"
done
```

## A2 再抽出

各回の入力は plan.json の base。references は台帳の候補、queries は実行する代替検索。リポジトリ直下で python scripts/a2_extract.py "$batch" を実行し、python scripts/a2_review.py "$batch" で抽出窓を確認する。curl、pdftotext と Python 3.11 標準ライブラリを使用。初回は最大50秒・再試行1回、以降は22秒。再取得時は別作業コピーで実施する。.a2/ は公開しない。テキスト化成功は該当箇所の存在を保証しない。バイト列のハッシュは今回取得分。OCRは未実施。

外部接続側で web.run system2_search_query 各1式、5件・3500トークン上限。既存URL以外で包蔵地・照会・事前相談・開発手続等の関連性が高い上位2件までを web.open で部分確認。掲載見出しは断片を含む。prior は既存候補、views は検索結果に対する取得記録。decision.rank の -1 は既存候補、正数は代替検索順位。判断は周辺文・適用範囲を点検して確定。原文では改行・空白を調整し、表の対象部分を取り出す。未採録は本工程の判断に限る。

UIDごとにレビューしたJSONを1行ずつ並べ、python scripts/a2_batch.py "$batch" < reviewed.jsonl で検査と反映。保存記録からの再現は入力版に最新scriptsと該当ログをコピーし、python scripts/recheck517.py apply "$batch" を実行。python scripts/verify517.py "$base_dir" "$batch" で元データと照合する。検索再実行とは区別する。

### A2全21回の最終照合

A2完了時のチェックアウトで以下を実行。更新前の斜里町・安平町のレビューは個別JSONの review_history に保持。最終ログでUID順・対象外差分・出典・初期記録と45ファイルの一致を検査する。

```sh
base=$(mktemp -d)
git archive 7eb426ec408047bae1f475ef0ce8af1c1f6bf429 | tar -x -C "$base"
python scripts/verify_a2.py "$base"
```

再取得のタイムアウト時は土庄町・国頭村で110秒、斜里町で120秒まで延長。安平町といちき串木野市ではテキスト抽出不能のため該当頁を画像で確認。相良村の直接取得403は検索サービスからの閲覧で補完。竹富町のように掲載ページが案内へのリンクの場合、検索順位のURLを保ったまま supplement.url と decision.linked_url に本文のURLを保存。追加取得を検索順位に混ぜない。引用の表記と現在の行政運用は別途照合する。

## A3 案内・添付・様式の再探索

Python 3.11、curl、pdftotext を使用。mainの入力版で以下を実行。未使用のバッチIDを指定する。

```sh
batch=A3-20261230-01
python scripts/a3_plan.py "$batch" "$(git rev-parse HEAD)"
python scripts/a3_links.py "$batch"
```

plan.json は前回 recheck_452/queries.csv と同じ式を除外し、fetches.csv のハッシュが記録されたURLを previous に整理する。URLのページ指定を除いて照合する。登録ページでは同一サイト等のリンク文字列とファイル名で優先度を付け、未取得候補を最大2件確認。.a3/ の本文キャッシュは公開しない。PDFはテキスト層のみでOCRなし。links.root は登録ページ、links.candidates は関連リンク、fetch は直接取得の記録。

検索は外部接続側から web.run system2_search_query を1式ずつ（5件・2500トークン上限）実行。案内・様式、開発手続、自治体名による横断、サイト内の広い条件の順。search は式番号、position は当該式の順位、rank は4式の結果をつなげた通番。title は表示見出しの断片を含む。前回の取得先は優先度を下げ、地名・ドメインと関連語の文脈から上位3資料まで web.open で部分確認する。リンクと本文の突合は個別に行う。検索結果の総数は重複・他自治体を含む。取得環境から確認できない値は null。decision.rank が -1 なら登録先からたどった prior を使用、正数なら hits の通番。掲載元からさらにリンクをたどった場合は linked_url に採録本文のURLを記録する。

レビュー済みのUID別JSONを1自治体1行で並べ、python scripts/a3_batch.py "$batch" < reviewed.jsonl で中断再開・基準版との差分検証・台帳更新を行う。再生成は保存ログとscriptsを各入力版にコピーし、python scripts/recheck517.py apply "$batch" を実行。未取得・未検出・未採録を区別し、該否照会の分類は後日行う。

A3全組の再適用検査は、入力版1a8e287の展開先を引数に python scripts/verify_a3.py /path/to/baseline をA3完了版で実行する。

## A4・A5の再試行と経路確認

対象の入力版で `python scripts/routes45.py A4 <入力コミットSHA>` を実行して計画を保存する。A5はA4反映後に同様に作成。末尾に run を付けると前回の取得ログの失敗先と登録先を自治体内で重複排除し、公式トップからの探索も行う。作業用 .routes は非公開。再取得は新しい作業場所で行う。

4式の検索と必要な補足検索は外部の検索接続で実施。順位はA3と同じ。routes の parent は同一配列の index、depth が null なら再試行、0ならトップ。navigation は web.open と web.click による追加確認で r0 から順に再試行先、parent は経路のキー（2850113x は佐用町の検索通番13からのリンク）。browser はブラウザでの補完。取得元により接続状況は異なる。表示成功にはメンテナンス画面等も含み、HTTP応答・転送・ハッシュ等の不明値は null または省略。検索順位外でも経路確認で根拠を得た資料は個別に照合する。

調査時はレビュー済みの自治体別JSONを1行ずつ `python scripts/batch45.py <batch_id>` の標準入力へ渡す。再現検査では当該 plan.json の base を展開し、完了版の scripts と当該ログディレクトリをコピーし、UID別JSONを各1行に圧縮して同じ処理を行う。データのみの再生成は `python scripts/recheck517.py apply <batch_id>`。未収録理由と手動再確認先は各ログの decision を参照。

## M1・M2の個別精査

入力版で `python scripts/manual_plan.py M1 <入力SHA> fetch` を実行。M2はM1反映後のSHAを指定する。計画を先に固定し、直接取得の作業用ファイルは .manual 内だけに保存。再取得は新しい作業場所で行う。指定資料の取得は direct、採録に使う指定先または別経路での表示は prior。取得方法は自動、文脈・採否は個別に確認。image_pages はPDF通番で目視確認したページ。画像確認とOCRは区別する。

追加検索は外部接続の web.run で各2式、各上位5件まで。順位はA3と同じ。views に検索結果の本文確認、linked にリンクの照合を記録。parent はUIDに検索通番を連結（UID単独なら指定資料）。非提供の取得属性はnull又は省略。review は検討経緯、decision は採否と注記。rank=-1は指定資料、正数は検索通番。原文の改行・空白・表の列区切りを整え、非連続箇所は空行で区分。行政への照会を明記しない事前調査や地区・事業限定の協議も範囲を明記して採録。実績・出土後の対応・該当後の届出だけでは採録しない。

レビュー済みJSONを1自治体1行で `python scripts/manual_batch.py <batch_id>` の標準入力に渡す。保存ログからの再生成は、plan.json の base の作業場所に完了版の scripts と該当バッチのログをコピーし、同ディレクトリの5桁UID別JSONを各1行に圧縮して同じ手順を実行。台帳と原文のみの再生成は `python scripts/recheck517.py apply <batch_id>`。

M2の追加検索は計画の additional と各ログの extra に記録。linked の parent が UID + x + 数字なら追加検索の順位。attachment は追加で取得したファイルの実形式と確認経過。検索経由で読めなくても直接取得できた場合は経路ごとに成否を保持する。画像確認には pdftoppm を使用し、RTF は連続する16進エスケープをCP932として部分抽出。調査当時の運用や事例を一般向けの現行手続として扱わない。
