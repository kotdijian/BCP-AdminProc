# 新規スレッドの再開用プロンプト

## 引き継ぎ・状況確認のみ

```text
https://github.com/kotdijian/BCP-AdminProc
全国の埋蔵文化財包蔵地の該否照会調査を引き継ぎます。まず最新mainのAGENTS.md、STATUS.md、HANDOVER.md、PROMPTS.mdを確認し、TASKS.csvをPythonで集計してください。手動確認表の現行シートのP・Q列を自治体コードで照合し、新規入力と未解決事項を簡潔に報告してください。ここでは再探索・分類・ファイル変更は行いません。全国データや過去ログの全文は展開しないでください。
```

## 手動結果の取り込み

```text
https://github.com/kotdijian/BCP-AdminProc
AGENTS.mdとSTATUS.mdを読み、共有した現行の「手動確認3件」シートのM3・M4のP・Q列を確認。
新たな入力だけを自治体コードで照合し、資料と原文を検証して取得方法・出典・経過を保存してください。
未入力は保留。原則10自治体単位でGitHubと作業表を同期・検証し、次へ自動進行。私有リンクを公開せず、検証後にGitHubのデータと進捗を更新してください。
```

## 進捗の照合のみ

```text
https://github.com/kotdijian/BCP-AdminProc
AGENTS.mdとSTATUS.mdを確認。PythonでTASKS.csvの担当・区分・状態別件数と
TextExamplesの抜粋有無を照合し、未収録理由と次の対象を簡潔に報告してください。
Web再探索・分類・ファイル変更は不要です。
```

過去の試験・完了工程の指示例は[旧版](https://github.com/kotdijian/BCP-AdminProc/blob/c2693b527629c1dac86929c95cae4beb86954d0e/PROMPTS.md)を参照。
