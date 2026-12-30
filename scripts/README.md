# 資料の収集・集計・再分類

Python 3.11以降の標準ライブラリで集計・分類を実行する。リポジトリのルートから、空の作業ディレクトリを出力先として指定する。

```sh
git rev-parse HEAD
python scripts/status_statistics.py
python scripts/test_classify_text.py
python scripts/classify_text.py TextExamples --output run1
python scripts/classify_text.py TextExamples --output run2
diff -qr run1 run2
python scripts/verify_classification.py
```

最後の検証コマンドはリポジトリの Analysis を対象に、入力・出力のハッシュ、UID、件数、明細の引用位置、保留の除外を検査する。再生成した出力を更新するときは、従前の判定・集計を保存してから、生成したファイルを Analysis に配置して検証する。

収録状況の集計は TextExamples、TASKS.csv、旧抜粋の照合台帳を読み、Analysis の source_status.csv、source_status_by_prefecture.csv、status_breakdown.csv を再生成する。分類は TextExamples と classify_text.py のみを使用する。対象外UIDはコードの HOLD に固定し、台帳更新時は両者を照合する。出力先を省略すると入力検査だけを行う。結果ファイルの定義は [Analysis](../Analysis/README.md) を参照。

## 出典の追加・再確認

- 対象UIDと検索範囲を定め、掲載元と添付資料を確認する。試行ごとに検索語・URL・取得状況を記録し、同じ取得結果を二重に採録しない。
- 原文の位置と条件を特定し、従来の段落と出典を保持した上で変更差分を保存する。取得できない場合は理由と再開条件を記録する。
- 保存記録からの再生成では入力版を固定し、作業用コピーに適用する。取得結果の再利用と外部への再検索を区別する。過去の版に依存する収集・校訂スクリプトは各スクリプトの入力仕様に従う。
- 変更対象外のUID、出典参照、初回記録と取得履歴の保存を検査する。分類と集計はデータの検査後に行う。

## 分類器の比較検証

[検証手順](../Analysis/validation_v31/README.md)に従い、標本と規則の固定を確認して比較する。候補版の全国試算は python scripts/classify_v31.py TextExamples --output /tmp/bcp-v31 で既存集計と分けて出力する。
