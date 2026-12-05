# ローカルCodex向け実機棚卸し手順

RG35XX H・Andromedaの現状を読み取りで調査し、MONOを復元できる状態にする。機器の設定変更、同期実行、テーマ切替、リストアは棚卸し段階では行わない。

## 1. ADB接続と読み取り確認

前回使用したPCに、ADBが既に有効な実機をUSBデータケーブルで接続する。PCで `adb devices` の状態が `device` であることを確認する。シリアルは記録・共有しない。複数台の場合はローカルで `adb -s <対象>` を選ぶ。ADBが無効なら、既存バックアップをローカルで読み取り専用マウントして代用する。

次の例は候補パスの有無だけを確認する。端末から持ち出すファイルは後から個別に選ぶ。

```sh
adb shell 'for p in /run/muos/storage/theme /run/muos/storage/info/catalogue /mnt/mmc/MUOS/application /mnt/sdcard/MUOS/application /opt/muos/config /opt/muos/share/task; do if test -d "$p"; then printf "%s\n" "$p"; fi; done'
```

## 2. 調査先と収集対象

| 調査先 | 調べて選別するもの |
|---|---|
| SD1／SD2の `MUOS/theme` と `/run/muos/storage/theme` | MONOの実パス、version.txt、画像・glyph・scheme・alternate。依存するoverrideは対象キーを個別に確認する。 |
| 実機のブート領域 | 実行時のストレージ定義からマウント先を同定。bootlogo.bmp、bat/battery_charge.bmpの存在と出所。パーティションを推測しない。 |
| SD1／SD2の `MUOS/application` | 独自の `mux_launch.sh`、実装、依存の版。Google Drive同期は方向・競合・削除・中断・対象を静的に確認。Scrappyは独自の素材・変換・テンプレートを選ぶ。 |
| Task Toolkit、`/opt/muos/share/task`、`MUOS/init` | ユーザー追加のタスクと起動スクリプト。上流同梱物と分ける。 |
| `/opt/muos/config`、標準言語・フォントの配置 | 許可した非機密の設定差分と独自翻訳だけを確認。セキュリティはサービスの有効・無効の確認に限定する。 |
| `MUOS/info/catalogue` | MONOが依存する自作画像と参照先。ROM名・利用履歴・第三者素材の一括収集を避ける。 |

認証ファイル（rclone.conf、OAuth情報、Wi-Fi設定、鍵、パスコード）、個人データ、ROM、BIOS、セーブ、ログ、キャッシュは回収対象外。実値の表示や `adb pull` によるディレクトリ一括回収を行わない。設定差分は許可したキーだけ手で転記し、接続先・ID・個人パスはプレースホルダーにする。ソースはデバイス上の元ファイルを共有せず、持ち出し前に秘密を除去したコピーで確認する。ファイル名にも個人情報が残らないよう確認する。

許可済みの素材を1件回収する場合は、ローカルの非Git作業領域にパスを指定して `adb pull <確認済みファイル> <ローカルの回収先>` を使う。読めない場合は権限や設定を変更せず、その項目を保留にする。ローカルで `sha256sum <確認済みファイル>` を実行し、SHA-256・サイズ・相対パス・取得元区分・日付を記録する。元データと転記・編集版を区別する。

## 3. GitHubへの振り分け

MONO素材とテーマ内設定は `muos-rg35xxh-mono-theme`、RETROは `muos-rg35xxh-retro-theme`、同期のコードと無害な設定例は `muos-rg35xxh-cloud-sync`。他のアプリとタスクは `muos-rg35xxh-toolkit`、非機密の端末設定差分と復元記録は `muos-rg35xxh-personal-config`。共有Catalogueは自作・再配布可能な素材だけを用途に沿って選び、MONOの復元に必要な依存は文書で参照する。登録前にステージ済みの差分を確認する。

## 4. MONOの保全と復元確認

変更前にMONOのテーマ資産、必要なoverrideと共有Catalogue、起動・充電・再起動・終了画像を識別し、許可した実物をローカルに保全する。SD区分、相対パス、版、SHA-256、実際の復元先、復元順を記録。既存バックアップに機密やユーザーデータが含まれる場合はローカルの管理下に残す。

復元テストは別途承認後、同じAndromedaとSD構成の予備SDだけで行う。テーマを復元し、依存設定・該当Catalogueファイルを戻し、テーマ選択後の起動・充電画像が元のハッシュと一致することを確認する。必要な場合だけ確認済みのブート画像を復元し、再起動・終了画像も確認する。同期を起動せず記録を残す。MONOの復元確認が終わるまでRETROを実機へ適用しない。
