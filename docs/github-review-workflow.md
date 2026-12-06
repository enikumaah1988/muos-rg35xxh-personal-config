# GitHubでのデザインレビュー

PRの作業ブランチをレビューの正本とし、`docs/previews/README.md` から全画面とレビュー台帳を参照します。ローカル保全物は素材照合・復元用です。

- [MONOの全画面レビュー](https://github.com/enikumaah1988/muos-rg35xxh-mono-theme/tree/implementation-preparation/docs/previews)
- [RETROの全画面レビュー](https://github.com/enikumaah1988/muos-rg35xxh-retro-theme/tree/implementation-preparation/docs/previews)

## レビューと対応

1. ドラフトPRの最新HEADと前回レビュー済みSHAを記録し、PRのFiles changedまたはGitHubのCompareで差分を開く。
2. 指摘に `M-REVIEW-NNN` または `R-REVIEW-NNN` の未使用IDを付ける。画面ID、対象HEAD、期待・観測結果、修正案をPRコメント、Issue、または各テーマの `docs/previews/review-log.md` に記録する。
3. Codexは同じ作業ブランチへ修正を積み、対応コミットを指摘IDに紐付ける。再レビューで確認したHEADと結果を追記する。
4. 実機でのみ確認できる項目は実機待ちと記録する。リリースと実機適用は別工程で管理する。

## 公開用プレビューの再生成

[共通プレビュー手順](preview-guide.md)の依存関係、公式Andromedaのフォント・override、参照するfrontendのスキーム既定値を用意します。公開用レンダリングでは標準素材のフォールバック画像を入力に渡さず、MONOは代替グリフ・電源カード・サンプル動画を使用します。RETROは候補パッケージとv0.3原本ZIP内でSHA-256が一致した画像・動画を使用します。なお、入力ZIPとTTFは配布物に含めません。

```text
python tools/prepare-public-previews.py --mono MONO-rebuilt.muxthm --retro RETRO-with-boot.muxthm --originals RETRO_materials_v0.3.zip --renderer tools/generate-previews.py --font "Noto Sans JP.ttf" --frontend theme.c --overrides override --output review-rendered
python tools/stage-public-previews.py --input review-rendered --output review-public --font "Noto Sans JP.ttf"
```

生成先の `mono/` と `retro/` に、15枚の原寸PNG、全画面一覧、選択状態、ヘッダー比較、GIF、設定・素材参照JSONが出力されます。既存の各テーマのレビュー入口と台帳を保持したうえで、生成結果を対応する `docs/previews/` に反映します。参照JSONに入力パッケージのハッシュと、原本を使用した画像・動画の一覧が入ります。
