# 新規チャットに貼る作業指示例

各例は独立して使用できる。必要なブロックを1つ選ぶ。

## 再開（標準）

```text
https://github.com/kotdijian/BCP-AdminProc
最新mainのAGENTS.mdとSTATUS.mdを読み、TASKS.csvで対象を照合して、
記載された次の作業を1バッチ実行してください。中断中の作業があれば先に復旧。
検証後に成果・処理ログ・進捗をGitHubに反映し、件数、例外、コミットと次の対象だけ報告してください。
```

## 最初の試験

```text
https://github.com/kotdijian/BCP-AdminProc
AGENTS.mdとSTATUS.mdを確認し、TASKS.csvを入力にした再取得・再探索のPython処理を整備してください。
A1の未着手をuid順に最大10件試行し、中断再開と二重登録防止を検証。
既存の452件用データを上書きせず、コード・手順・結果・進捗をmainへ反映。残りの本処理には進まないでください。
```

## 追加自動処理（試験後）

```text
https://github.com/kotdijian/BCP-AdminProc
AGENTS.mdとSTATUS.mdを確認し、A1〜A5の未完了バッチを優先して再開。
未着手分は区分・uid順に最大25自治体を処理してください。検索案と実行ログを区別し、
未収録理由を記録。対象外差分を検査してJSON・CSV・ログ・進捗をGitHubへ反映してください。
```

## 個別精査

```text
https://github.com/kotdijian/BCP-AdminProc
AGENTS.mdとSTATUS.mdを確認し、M1、次にM2の順で未着手を最大8件精査してください。
TASKS.csvの確認事項と出典を使い、条項・図表の前後と適用条件を確認。
原文と注記を分け、出典・作業記録・進捗をGitHubに反映。類型判定は行わないでください。
```

## 手動結果の取り込み

```text
https://github.com/kotdijian/BCP-AdminProc
AGENTS.mdとSTATUS.mdを読み、共有した「手動確認53件」シートのM3・M4のP・Q列を確認。
新たな入力だけを自治体コードで照合し、資料と原文を検証して取得方法・出典・経過を保存してください。
未入力は保留。私有リンクを公開せず、検証後にGitHubのデータと進捗を更新してください。
```

## 進捗の照合のみ

```text
https://github.com/kotdijian/BCP-AdminProc
AGENTS.mdとSTATUS.mdを確認。PythonでTASKS.csvの担当・区分・状態別件数と
TextExamplesの抜粋有無を照合し、未収録理由と次の対象を簡潔に報告してください。
Web再探索・分類・ファイル変更は不要です。
```
