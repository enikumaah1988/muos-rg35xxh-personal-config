# 任意の機種名略称（オフライン試作）

[承認済み方針](https://github.com/enikumaah1988/muos-rg35xxh-personal-config/pull/1#issuecomment-7456677941) · [RETRO側 R-REVIEW-013](https://github.com/enikumaah1988/muos-rg35xxh-retro-theme/blob/implementation-preparation/docs/previews/review-log.md)

Andromeda 2606.0のFriendly Folderを使う共有設定です。採用するとRETROだけでなくMONOなどの表示名にも影響します。既定ではこのパックを適用しません。ROMフォルダー名、コア割当、ゲーム情報、同期対象は変更しません。

## 照合と比較

[公式タグの探索処理](https://github.com/MustardOS/frontend/blob/2606.0_Andromeda/common/platform/sysinfo.c#L428-L451)では `name/folder.json` を USB → SD2 → ROM側ストレージ → 同梱 `/opt/muos/share/info` から最初に見つかった一つだけ読みます。複数のファイルはマージされません。[muxshare.c](https://github.com/MustardOS/frontend/blob/2606.0_Andromeda/module/muxshare.c#L520-L535) は実フォルダー名を小文字にしてキー照合し、[muxplore.c](https://github.com/MustardOS/frontend/blob/2606.0_Andromeda/module/muxplore.c#L638-L722) はFriendly Folderが有効でJSONが有効なときに名称を取得します。件数表示が有効な場合は名称決定後に ` (件数)` を付加します。

公式Andromedaイメージ db2a3bd0の実ファイルから、公開設定例の13キー（FC/SFC/GB/GBC/GBA/PS/MD/PCE/N64の別名を含む）が文字列値で存在することを確認しました。ADBの端末一覧は空だったため、今回の実機ディレクトリ名は未確認です。例のキーを実機データとして扱わず、適用時には利用者が読み取りで確認した名前と交差するキーだけを使用してください。[標準名・略称・同じ件数のプレビュー](friendly-folder-comparison.png)

## オフライン作業コピーへの適用・復元

Python 3.12以降が必要です。

1. 稼働環境の探索順から有効な `folder.json` を特定し、PC上の別ディレクトリへコピーします。共有ファイルが存在しない場合は同梱版をコピーします。実フォルダー名を読み取りで確認し、PC上の `confirmed.txt` に一行ずつ転記します。名前一覧はGitHubに登録しません。
2. [設定例](../examples/abbreviations.example.json)を私用の `my-overrides.json` へコピーし、確認済みかつ既存定義にあるキーだけを残します。
3. `python tools/friendly-folders.py plan <offline>/folder.json --overrides my-overrides.json --confirmed confirmed.txt` で対象キーの差分と現在・変更後のSHA-256を確認します。planは読み取りのみです。
4. 明示適用が必要な場合のみ同じ引数で `plan` を `apply` に変更し、`--expect <現在のSHA-256>` を追加します。ツールは作業コピーと同じ場所に上書き禁止の `folder.json.before-abbreviations` を作成し、対象JSONを置換します。変更しなかったキーの値を保持し、JSONの整形は正規化します。MUOS配下やリンク経由の対象を拒否します。
5. `python tools/friendly-folders.py restore <offline>/folder.json --expect <現在の変更後SHA-256>` で保全したバイト列へ復元します。保全ファイルは残ります。

端末への配置とFriendly Folderの有効化は本試作外です。手動での環境反映は別工程とし、USBなどの上位パスが選ばれる場合にも注意します。

## 静的検証

`python tools/test-friendly-folders.py` の2テストがPASSしました。未確認キー・未定義キー・重複JSONキーを拒否し、dry-runはバイト列を維持、誤ったSHA-256では適用・復元を拒否、無関係な名称を維持でき、復元後は元ファイルとバイト単位で一致しました。件数付き比較は公式の表示順を再現したダミーデータです。実機適用は未実施です。
