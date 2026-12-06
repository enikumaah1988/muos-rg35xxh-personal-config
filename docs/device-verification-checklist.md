# 予備SDの復元・テーマ検証チェックリスト

対象はRG35XX HとAndromeda 2606.0（db2a3bd0）。実施前に予備SD 1・2の識別、対象、手順の承認を得ます。稼働中のSDは取り外して保管し、検証中の同期は停止状態を維持します。

## MONOの復元

- [ ] 保全コピーの旧MONOと現行テスト版、起動・充電BMP、承認済み設定値をローカル台帳と照合した。
- [ ] 予備SDへ現行 `MONO Fixed 640 Test` を復元し、テーマ・フォント・言語・表示設定と必要なCatalogue素材を確認した。
- [ ] 起動・充電BMPは選択前後でハッシュを記録した。表示、再起動、終了、動画スクリーンセーバーからの復帰を確認した。
- [ ] 現行の復元を確認してから、MONO候補を別工程で検証し、テーマ表示名・640×480の各画面・退避手順を確認した。

## RETRO v1.0候補の検証

RETRO固有の全15画面・14指摘、操作、期待結果、記録様式はRETRO側のチェックリストで管理します。[RETROの実機検証項目](https://github.com/enikumaah1988/muos-rg35xxh-retro-theme/blob/implementation-preparation/docs/device-validation.md) · [候補パッケージのSHA-256](https://github.com/enikumaah1988/muos-rg35xxh-retro-theme/blob/implementation-preparation/docs/release-package-manifest.json)

- [ ] MONOの復元結果を記録し、RETRO適用前に対象予備SDと手順の承認を得た。
- [ ] 通常版・起動画面付き版をそれぞれ復元済みの同じ基準から検証できるよう、共有ブート領域、必要な共有Catalogue、設定の退避とハッシュ記録を用意した。
- [ ] 両版について適用前・直後・再起動後・切り戻し後を区別し、起動BMP・充電BMPと機種固有のコピー先（存在時）、共有Catalogue、設定を照合した。通常版でも既定BMPを書き込む場合がある。
- [ ] 予備SDでMONOへ切り戻し、起動・充電、共有資産、端末設定を復元した。実機証跡と静的プレビューの結果を別に管理した。

予備SDの識別、書き込み承認、復元・テーマ検証は未実施です。端末固有の設定実値とログ、実機バックアップはローカルで管理します。
