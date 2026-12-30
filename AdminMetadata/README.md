# AdminMetadata — 自治体・行政属性データ

[共通仕様](../README.md)に従い、municipalities.csv はUIDごとに1行とする。[TextExamples](../TextExamples/README.md)と照合する。

| フィールド | 内容 |
| --- | --- |
| uid | 5桁自治体UID（主キー、文字列） |
| municipality_name | 自治体名 |
| municipality_type | 都道府県、政令指定市、特別区、市町村 |
| prefecture_code | 2桁都道府県コード |
| parent_prefecture_uid | 基礎自治体が属する都道府県UID（都道府県自身は空欄） |
| article93_1_receiving_authority | 第93条1項の受理主体として既収集時に記録された名称 |
| article93_2_instruction_authority | 第93条2項の指示決定主体として既収集時に記録された名称 |
| article93_authority_type | 事務区分（法定権限・条例移譲・受理のみ・県処理等・未確認） |
| article93_delegation_routing_caveats | 移譲の範囲、進達・経由、留保、確認上の注意 |
| article93_verification_status | 権限の確認状態 |
| heritage_department_affiliation | 文化財担当の行政組織上の所属（教育委員会系、首長部局系、未確認等） |
| heritage_department_name | 担当部局名（確認できる範囲） |
| heritage_department_caveats | 所属根拠・補助執行、機械抽出等の留保 |
| heritage_department_verification_status | 所属の確認状態 |
| checked_on | 既収集時の確認日 |

## 根拠資料

同一UIDの[SourceMetadata/source_roles.csv](../SourceMetadata/source_roles.csv)における `article93_evidence` と `department_evidence` を、[SourceMetadata/sources.csv](../SourceMetadata/sources.csv)のsource_idと結合する。これにより複数根拠URLも個別に参照できる。行政属性を独立して更新する際は根拠URLと状態も更新する。

権限移譲未確認を非移譲と解釈しない。受理・窓口受付・進達・指示決定を区別する。原則の法令だけを確認したレコードは個別の自治体で権限を確定したものではなく、所属欄の機械抽出候補も原典再照合を要する。今回の移行は現行法令・組織の新規調査ではない。

分析上の分類・文言強度は[Analysis](../Analysis/README.md)に保存する。

[委託関係](delegations.csv)は delegator_uid と receiver_uid で結合し、[履歴](delegation_history.csv)で委託開始と受託側の組織改編を区別する。権限移譲と事務委託を混同しない。
