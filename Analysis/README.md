# 集計表と再分類データ

[収録統計](source_status.csv) ｜ [全国の類型](classification_summary.csv) ｜ [代表類型と強度](class_strength_summary.csv) ｜ [自治体別判定](classification.csv) ｜ [判定根拠](classification_details.csv) ｜ [実行方法](../scripts/README.md)

## 収録状態の集計

- source_status.csv は全国、都道府県、市区町村計、政令指定市、特別区、その他の市町村（市町村行）の集計。市区町村計は下位3行の小計。source_status_by_prefecture.csv は都道府県自身を除く域内の市区町村。
- collected は非空の原文抜粋がある自治体。coverage_pct は総数に対する百分率。uncollected は no_excerpt（確認範囲で採録なし）と held（未解決）の合計。eligible は総数から held を除いた分類対象。過去資料と関連資料も収録数には含める。
- single、multiple は抜粋が1件、複数件の自治体数。mean、median、minimum、maximum、population_sd は収録自治体当たりの抜粋数の平均、中央値、最小、最大、母標準偏差。
- status_breakdown.csv は追跡台帳、旧抜粋の照合、抜粋の時点を別母集団で集計。母数が異なる行を合算しない。

## 判定の読み方

[分類定義](../README.md)に基づく規則判定。原文を人が全件判定した正解データではない。原文にない前後関係や省略された要請の対象は復元しない。特に短い見出し、断片、表、否定、手続案内と照会の併記では判定が変わり得る。

| status | 意味 |
|---|---|
| hold | 収集保留。類型・強度は空欄。分母から除く |
| no_excerpt | 採録なし。U、強度NA。照会不要とは解釈しない |
| auto | 機械判定。規則上の留保に該当しない |
| review | 機械判定に留保あり。類型別集計には含む。reason と明細を確認する |

- classification.csv は1自治体1行。class は代表類型、subclass は代表類型内の細分、wording_strength は代表強度。observed_strengths は代表類型内の数値強度を縦棒で列挙。複数強度がある場合、代表値はNAとし明細を保持する。強度0は選択、NAは単一の強度を割り当てられないことを示す。
- classification_details.csv は判定に用いた文と細分の組。uidでJSONを特定し、paragraph（1始まり。資料名や注記を含めた段落配列）、start、end（0始まり、終端を含まない）を使って原文を復元できる。source_id と url は段落に明示された場合のみ出力。自動分類に使える文がない場合、明細は生じない。
- 開発一般の要請と特定条件の併記はAを主とし、Bを明細に残す。Bと地図利用が併存すればBを優先する。一般要請と自己確認の明示的な選択が競合した場合はDで留保する。地図を閲覧できることだけでは要請を取り消さない。C・Dと、収録があるUは全件を確認対象にする。
- classification_summary.csv と classification_by_prefecture.csv は代表類型の集計。class_strength_summary.csv は代表類型×代表強度で各自治体を1回だけ数える。
- subclass_strength_summary.csv はA・Bの細分と強度の各組に同じ自治体を1回ずつ計上。C・D・Uは代表判定を集計する。複数条件のため細分別の合計は自治体数と一致しない。classification_matrix.csv は判定例。
- manifest.json は入力JSON・コード・出力CSVのSHA-256、Unicode版、保留UIDを記録する。分類の入力は TextExamples とコード内の対象外リスト。旧判定、行政属性、観測表による補完は行わない。
- [旧版](historical/pre_reclassification/) の一致度、四象限、感度分析は旧判定に基づく。現行の再分類結果に結合しない。

[前回分類との比較検証](validation/README.md)には、同じ原文での一致度・類型遷移と、旧入力での再実行結果を収録する。

[改修候補の層化標本による検証](validation_v31/README.md)に参照判定・比較結果・再現手順を収録する。

[5項目のアブレーション分析](ablation/README.md)で改修項目別の寄与と相互作用を確認できる。

[一般条件と限定条件の優先規則の検証](validation_scope/README.md)に、現行版との比較と新規標本の参照判定を収録する。

[PythonとLLMの全国比較](llm_comparison/README.md)に一致度、分類間のクロス表、研究者用標本の抽出設計を収録する。
