# RG35XX Hの環境構成と復元手順

対象はRG35XX H、MustardOS 2606.0 Andromeda、ビルド `db2a3bd0`、SD1とSD2の構成です。

- SD1のブート領域には `bootlogo.bmp` と `bat/battery_charge.bmp` が置かれます。対象機器でマウント先を確認します。
- SD2の `MUOS/theme/` がテーマの配置先です。保全した旧MONOと現行候補の原本はローカル管理です。
- 共用CatalogueはSD2の `MUOS/info/catalogue/` です。対象表示に必要で、出所を確認できた素材を個別に復元します。

## 公開可能な設定差分

| 設定 | 公式初期値 | 確認した値 |
| --- | --- | --- |
| `settings/general/language` | English | Japanese |
| `settings/advanced/font` | 2 | 0 |
| `settings/font/directory` | 空 | Japanese |
| `settings/font/name` | Noto Sans | Noto Sans JP |
| `settings/general/theme_scaling` | 1 | 0 |
| `visual/battery` | 2 | 0 |
| `visual/bluetooth` | 0 | 1 |
| `visual/network` | 0 | 1 |
| `visual/boxart` | 1 | 2 |
| `visual/boxartalign` | 6 | 8 |
| `visual/boxartpadding` | 15 | 0 |
| `visual/boxartplaceholder` | 0 | 1 |
| `visual/boxartscale` | 0 | 100 |
| `settings/power/saver_type` | 0 | 12（Video Wallpaper） |

Noto Sans JPは同梱フォントを参照します。カスタム翻訳を復元する場合は、同じビルドで確認済みの差分をローカルから適用します。

## 承認後の予備SDでの検証

1. 同じAndromedaビルドとSD構成の予備SDを特定する。保全したファイルをローカルのSHA-256台帳と照合する。
2. 現行テーマの保全コピーをSD2の `MUOS/theme/` に復元し、必要な設定とCatalogueの個別素材を戻す。
3. 予備SD上で現行テーマを選び、表示、起動、充電、再起動、終了を照合する。ブートBMPはテーマ選択で更新され得るため、書き込み先を確認し、必要な場合にだけ保全コピーから復元する。
4. 現行テーマの復元を確認した後、MONO候補を別工程で検証する。同期は検証中も起動しない。

実施前に予備SDと手順の承認を得ます。2026年12月6日時点で実機復元は未検証です。
