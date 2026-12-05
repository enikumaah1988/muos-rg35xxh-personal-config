# RG35XX H 資産棚卸し・初回登録案

基準は Andromeda 2606.0。公式比較点は frontend `876f00d5` と internal `db2a3bd0`。本書のパスは実機で確定する候補。スコープは読み取り調査と計画策定。

## 調査状況とアクセス

Cloud 側の作業領域には既存調査の CSV 3点と RETRO v0.3 がある。共有領域に実機由来のファイルは確認できず、SDのマウント、USBデバイス公開、ADBクライアント、ADBサーバー指定は確認できなかった。実機とユーザーPC内の資産は接続待ち。既存GitHubの資産は前回の接続済み検索でも取得できなかった。過去の調査はこのディレクトリに保存しておく。

前回接続したPCで、すでにADBモードになっている実機をUSBデータケーブルで接続し、ローカルで `adb devices` の状態列が `device` になることを確認する。シリアルの共有は不要。複数台の場合は対象をローカルで明示する。Cloud に接続済みUSBを渡せない場合は、以下の対象だけを含む秘密情報除去済みのローカル資料を提供する。ADBを新たに有効化する必要がある場合は今回の変更範囲外。既存のSDバックアップがあれば、ローカルの読み取り専用マウントでの確認も可能。

## 初回登録対象と初期構成

| リポジトリ | 具体的な候補 | ステータス |
|---|---|---|
| muos-rg35xxh-mono-theme | `theme/MONO/` に現行テーマの version.txt、スキーム、画像、glyph、許諾済みフォント。READMEに解像度、依存設定、復元方法 | 実機由来の名前・内容は未確認 |
| muos-rg35xxh-retro-theme | `materials/` に承認済み149点を登録候補化。 `theme/RETRO/` は後工程の生成・配置結果。README表題はコピーの正本化時にv0.3へ修正 | 149点の実在とZIPのCRC確認済み。登録、改名、変換は未実行 |
| muos-rg35xxh-cloud-sync | `app/` に実機から同定する mux_launch.sh と同期コード。設定例は実値を含まないテンプレート。READMEに依存・同期方向・機種別プロファイル・競合処理 | 実体待ち |
| muos-rg35xxh-toolkit | `apps/`、`tasks/` に独自ランチャー・Task Toolkitスクリプト・Scrappy用の独自テンプレートや変換スクリプト | 実体待ち |
| muos-rg35xxh-personal-config | `config/` に許可リストで選んだ端末設定差分、個人向け日本語差分、再構築時の版対応。機密を含まない共有Catalogueの構成・参照表 | 実体待ち |

全リポジトリをPrivateで開始する方針。READMEの本文・コードコメント・履歴は日本語、パスと識別子は英語、ライセンスは原文。既存OEM・第三者素材は出典と再配布条件を確認して登録対象を決定する。

## 接続後に確認する範囲

- `/run/muos/storage/theme` とSD1・SD2側の `MUOS/theme` の対応。MONOの素材、解像度別・alternate・override、テーマ選択状態、再起動・終了画面の実際の優先順。
- 起動パーティションの bootlogo.bmp、bat/battery_charge.bmp の有無。デバイス別bootlogo処理、標準からの差分、テーマ切替時に再生成される内容。マウントの識別には公式の実行時ストレージ設定を用い、パーティション番号は推測しない。
- `MUOS/application` のSD1・SD2双方。独自アプリのランチャー、配置、コードと生成物、依存バージョン。同期は方向、起動契機、対象と除外、競合・削除、機種別設定、ロック、復旧をコードで確認。rcloneの認証ファイル・状態・ログは内容取得対象から除外する。
- Task Toolkit のユーザー追加タスクと標準タスクの差分、MUOS/initなどのユーザースクリプト、独自起動フック。Scrappy本体の版と独自テンプレート・設定項目の構造を確認し、資格情報入り設定、キャッシュ、ログを取得しない。
- `/opt/muos/config` の設定は許可リストで確認。日本語の設定・上書き翻訳・フォントを公式版と比較。セキュリティはサービスの有効／無効などの状態に限定し、パスコード・鍵・ネットワーク識別子を取得しない。
- 共有 `MUOS/info/catalogue` は、フォルダー・アプリ向けアイコン、代替画像、ゲーム画像・説明文を区別する。ROM名や利用履歴を含む一覧は転送せず、必要な自作素材だけを選ぶ。パッケージ、プロファイル、両SD上のその他の独自ファイルも走査し、公式版と由来を比較する。実体を参照できるまでは未確認。

## MONOの保全・復元計画

1. 変更前に、MONOテーマ、依存するoverride、復元に必要な非機密設定、該当する自作Catalogue画像、ブート画像と充電画像を個別に保全する。SD1・SD2、公式タグ、取得日時、相対パス、適用先、ハッシュを記録する。画像の取得に先立ち個人情報の有無を確認する。
2. GitHubにはレビュー済みのソース・素材・設定例だけを入れる。実機復旧用の元データの保全はユーザーのローカル管理として扱う。標準の選択式バックアップを使う場合も、設定・アプリ・ネットワークを一括収集すると機密や個人データが混ざり得るため、対象選択を事前に確認する。利用者のROM・セーブ、認証値は棚卸し資料とGitHubの両方から除外する。
3. 承認後に同じAndromedaと同じストレージ構成の予備SDで、テーマ→必要な設定→依存素材の順に復元する。テーマ適用後に公式処理でブート画像が変わるため、最後に起動・充電・再起動・終了とテーマ切替後のハッシュを確認する。共有Catalogueは該当するファイルだけを復元する。同期は復元確認中も起動せず、既存端末の動作には触れない。

## RETRO初回素材と配置方針

受領ZIPのSHA-256は `3ace1ec89430350f5362bfafd848b79ad5db6008dfbde12d63f19a8162c5b803`。初回素材候補は README.md、generate.py、generate_header.py、generate_submenus.py、header_scheme.ini、bootlogo.bmp、reboot.png、shutdown.png、screensaver.mp4、screensaver.png、プレビュー類、glyph/、image/wall/、catalogue_candidates/、design_only/。元ZIPを保全し、以前の素材検証結果を引き継ぐ。

メイングリッドの8原画は `glyph/muxlaunch` にある。後工程で `image/grid/muxlaunch/{explore,collection,history,apps,info,config,reboot,shutdown}.svg` を候補にし、必要なら元デザインを保ったPNG変換を比較する。選択枠と日本語ラベルは標準動作を先に確認。共有Catalogue素材およびブート領域への反映は、MONO保全と復元を確認した後に判断する。

## 主なリスク

- テーマ切替でテーマフォルダー外の起動・充電画像が変わる。同じ名前の共有Catalogue画像も双方に影響する。
- 広範囲な端末設定・アプリフォルダーのコピーには認証情報、個人のパス、履歴、ログが入り得る。ファイル単位で許可し、値や状態ファイルの一括取得は避ける。
- 同期スクリプトの実行や設定の自動復元は、競合・削除を起こし得る。まず静的に確認する。
- 素材の形式一致だけでは実機上のSVG描画、読み込み優先順位、動画ループを確定できない。C改修は保留し、当面は公式Andromedaの機能で検証する。

参照資料は [Andromedaのテーマ・ブート画像処理](https://github.com/MustardOS/internal/blob/db2a3bd0/script/var/theme.sh)、[Andromedaのアーカイブ復元処理](https://github.com/MustardOS/internal/blob/db2a3bd0/script/mux/extract.sh)、[公式Catalogueの命名と構造](https://muos.dev/installation/catalogue)。
