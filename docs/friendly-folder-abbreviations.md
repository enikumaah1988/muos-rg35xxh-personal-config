# 任意の機種名略称（オフライン試作）

[承認済み方針](https://github.com/enikumaah1988/muos-rg35xxh-personal-config/pull/1#issuecomment-7456677941) · [RETRO側 R-REVIEW-013](https://github.com/enikumaah1988/muos-rg35xxh-retro-theme/blob/implementation-preparation/docs/previews/review-log.md)

Andromeda 2606.0のFriendly Folderを使う共有設定です。採用するとRETROだけでなくMONOなどの表示名にも影響します。既定ではこのパックを適用しません。ROMフォルダー名、コア割当、ゲーム情報、同期対象は変更しません。

## 照合と比較

[公式タグの探索処理](https://github.com/MustardOS/frontend/blob/2606.0_Andromeda/common/platform/sysinfo.c#L428-L451)では `name/folder.json` を USB → SD2 → ROM側ストレージ → 同梱 `/opt/muos/share/info` から最初に見つかった一つだけ読みます。複数のファイルはマージされません。[muxshare.c](https://github.com/MustardOS/frontend/blob/2606.0_Andromeda/module/muxshare.c#L520-L535) は実フォルダー名を小文字にしてキー照合し、[muxplore.c](https://github.com/MustardOS/frontend/blob/2606.0_Andromeda/module/muxplore.c#L638-L722) はFriendly Folderが有効でJSONが有効なときに名称を取得します。件数表示が有効な場合は名称決定後に ` (件数)` を付加します。

公式Andromedaイメージ db2a3bd0の実ファイルから、公開設定例の13キー（FC/SFC/GB/GBC/GBA/PS/MD/PCE/N64の別名を含む）が文字列値で存在することを確認しました。ADBの端末一覧は空だったため、今回の実機ディレクトリ名は未確認です。例のキーを実機データとして扱わず、適用時には利用者が読み取りで確認した名前と交差するキーだけを使用してください。[標準名・略称・同じ件数のプレビュー](friendly-folder-comparison.png)

## オフライン作業コピーへの適用・復元

Python 3.12以降。PC上に独立した作業ディレクトリを作り、有効な `folder.json`、確認済み名 `confirmed.txt`、編集用 `my-overrides.json` をその内側にコピーします。実機・SDは直接操作しないでください。Windowsでは固定ディスク判定を使い、ルート外、MUOS配下、リンク、ジャンクションを拒否します。別名で接続されたSDやディスクイメージが固定ディスクとして見える場合を完全には判別できません。

```text
python tools/friendly-folders.py plan folder.json --root "<offline>" --overrides my-overrides.json --confirmed confirmed.txt
python tools/friendly-folders.py apply folder.json --root "<offline>" --overrides my-overrides.json --confirmed confirmed.txt --expect "<planの現在SHA-256>"
python tools/friendly-folders.py restore folder.json --root "<offline>" --expect "<適用後SHA-256>"
```

planは対象キーの差分を表示するだけです。確認済みフォルダー間で略称が重複すると警告し、applyは停止します。例として `fc` と `nes` の両方を確認済みにした場合、両方を `FC` にすると件数なしで区別できず、件数ありでも `FC (12)` のように同じ件数になり得ます。実際の件数で重複を許可することはありません。公開設定例から不要なキーを取り除くか、別ラベルを指定してください。

applyは変更前の `folder.json.before-abbreviations` と `folder.json.abbreviations-record.json` を排他的に作ります。記録には作業ルートからの対象・バックアップ相対パス、変更前・変更後・保全コピーのSHA-256を記録します。既存のどちらかがあると上書きせず停止します。復元は記録とバックアップを照合し、現在ファイルが変更後SHA-256のままの場合にだけ元のバイト列へ戻します。

失敗や中断があった場合は対象・バックアップ・記録を別のPC作業領域にコピーして残します。記録があり現在が変更後SHA-256なら復元手順を使用できます。現在が変更前SHA-256ならファイル置換前の中断である可能性があります。記録欠落・保全コピー改変・適用後の別編集・その他の不一致では自動復元を繰り返さず、保全したコピーを手動で照合し、必要な編集を新しい作業ルートへ取り込んでください。レシートはハッシュ照合用で、署名付きの改変防止記録ではありません。

## 静的検証結果

`python tools/test-friendly-folders.py` の10テストがPASSしました。対象キー限定、dry-run、元ファイルのバイト一致復元、既存サイドカーを保持、保全ファイル改変、記録不一致、適用後の別編集、ルート逸脱、リンク／ジャンクション検出分岐、重複、適用前ハッシュ不一致を含みます。実リンク作成が検証環境で拒否されたため、リンク／ジャンクションはOS検出結果を模擬したテストです。端末のフォルダー名と実機適用は今回未確認です。

## レビュー台帳

| 対象 | 対応 | 状態 |
| --- | --- | --- |
| [安全性追加修正](https://github.com/enikumaah1988/muos-rg35xxh-personal-config/pull/1#issuecomment-7456831078) | [`3710e3001710`](https://github.com/enikumaah1988/muos-rg35xxh-personal-config/commit/3710e30017106adc3734d57474672831a3c7b751) | 異常系を含む10件PASS・再レビュー待ち・端末未適用 |
