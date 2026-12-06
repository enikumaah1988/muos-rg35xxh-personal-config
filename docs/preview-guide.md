# MONO・RETRO 静的プレビュー

対象はRG35XX H、Andromeda 2606.0（db2a3bd0）、640×480。PNGはパッケージに基づくPC上の静的レンダリングです。実機スクリーンショットではありません。

## 再生成

Python 3、Pillow 13.0.0、resvg-py 0.5.0、FFmpegとFFprobeを用意します。両テーマの検証パッケージと、同じAndromedaのローカル公式rootfsから取り出した次の入力を指定します。

- フォント `/opt/muos/share/font/internal/Japanese/Noto Sans JP.ttf`
- 画像フォールバック `/opt/muos/share/theme/MustardOS/`
- 共通override `/opt/muos/share/theme/override/`
- Cの既定値参照 [frontendのtheme.c（876f00d5）](https://github.com/MustardOS/frontend/blob/876f00d5/common/display/theme.c)。読み取り専用の参照です。

```text
python -m pip install Pillow==13.0.0 resvg-py==0.5.0
python tools/generate-previews.py --mono MONO-rebuilt.muxthm --retro RETRO-with-boot.muxthm --font "Noto Sans JP.ttf" --stock MustardOS --overrides override --frontend theme.c --output review
```

ローカルのレビューZIPではスクリプトは直下にあります。ZIPを展開して実行する場合はコマンドのスクリプトパスを `generate-previews.py` に読み替えてください。片方のテーマ引数だけで生成できます。両方を指定すると画面別・選択状態・ヘッダー比較も生成します。既定のヘッダータイトルは非表示です。検証対象の端末設定で有効な場合だけ `--header-title` を指定します。

生成品はM01〜M15とR01〜R15、選択位置・非選択・ヘッダー状態の差分、全画面一覧、比較画像、パッケージから取り出したMP4と確認用GIFです。`render-references.json` に各画面の読込INI順、適用設定、素材パス、媒体情報を記録します。

## 描画と例外

- INIはCで初期化される読取可能な数値→解像度優先のglobal/default/画面INI→alternate→共通overrideの順です。ファイルに存在する配色、グリッドの行列・位置・セル寸法、リスト幅・行高、ヘッダーとフッターの高さ、フォント指定、透明度を使用します。Noto Sans JPの実測SHA-256は `7b8bbb543db880657eca298118e701a09fadeaac3e417a5012040ec98336d9c2` です。
- 右側アートは自作ダミーです。短い日本語タイトルに表示し、長いタイトルを選ぶ例では空にします。実際のCatalogueの検索順、プレースホルダー、アートの拡縮と位置は未検証です。
- LVGLとPillow／resvgの文字送り、既定フォントサイズ、座標の丸め、アイコンサイズ、フォーカス時の表示、マスク・影、ダイアログ、フッター操作項目と詳細画面は差があり得ます。R/M10とR/M11は画面別テーマ配色を使った構造近似です。端末設定に依存する時刻・接続・電池は固定テスト値です。
- RETROの4色マークと左寄せ時計が近接します。座標変更は行わず、実機のフォント位置とともにレビューします。ゲーム一覧はRETROが幅384px・7行、MONOが幅352px・9行相当でした。MONOのメインは現行のリストです。
- MONOの起動・再起動・終了はパッケージPNGと該当JSON、RETROの起動はv0.3のBMPを参照します。専用の充電画像がない場合の起動BMP流用を表示しました。実機の書き込みと充電ブート時の表示は未検証です。
- MP4は両方ともH.264、640×480、無音です。RETROは3.2秒、MONOは8.0秒。先頭と末尾付近のRGB平均差は0–255尺度でRETRO 0.19、MONO 1.77。GIFは確認用に12fpsへ変換したため、実機のループ性能・操作復帰・元動画のフレームタイミングは評価対象外です。

[muOSのテーマ構造](https://muos.dev/themes/structure) · [muOSのスキーム仕様](https://muos.dev/themes/scheme)
