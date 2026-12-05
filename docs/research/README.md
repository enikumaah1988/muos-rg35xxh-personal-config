# muOSソース調査

既存のCSVと棚卸し台帳をここに複製した。数値集計、設定名、パス、公開コミット参照、独自の分析が対象。上流ソース本文・配布イメージ・実機データは同梱していない。専用researchリポジトリの作成は保留。

- [ファイル別変更履歴](muos-file-history.csv)
- [改名履歴](muos-renames.csv)
- [Supernovaスタイル一覧](menu-styles.csv)
- [実機資産棚卸し台帳](asset-inventory.md)

Andromedaは公式frontendタグ `876f00d5`。Pixie、Goose、Jacarandaは配布物のfrontendリビジョンを確定できなかったため公開時期近傍の観測点を使った。試験したExplore／Collection入替差分はAndromedaで直接適用でき、旧版の観測点と開発mainでは不適用。変更頻度以外の主な要因は実行単位の変更、共通関数・入力・テーマの移動、表示順と遷移テーブルの結合。

Supernovaの調査はfrontend `47526082` に固定。Pre-release識別子はinternal `3781e7084` に一致するが配布バイナリ内のfrontendは未特定。23組み込みスタイル、Theme Lab、テーマセル配置・組み込みスタイル調整・コンテンツ一覧の3種類のJSONを確認。並べ替え後のX・Start＋Xの位置依存は回帰候補。現在のテーマは正式版Andromedaで組み、Supernovaの機能を必須としない。

参照点は [Andromedaタグ](https://github.com/MustardOS/frontend/releases/tag/2606.0_Andromeda)、[Supernova開発ソース](https://github.com/MustardOS/frontend/tree/47526082ad1a3ee200d35737854be908289faf01)、[Supernova Pre-release](https://github.com/MustardOS/release/releases/tag/2612_SUPERNOVA)。
