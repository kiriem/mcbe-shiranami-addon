# ビルドとテスト

[README](../README.md) ｜ [操作ガイド](guide.md) ｜ [モデル資料](models.md)

プレイ用のファイルは [dist](../dist/) にあります。以下はモデルやスクリプトを変更する方向けの手順です。

## ディレクトリ

| 場所 | 内容 |
| --- | --- |
| [src/scripts](../src/scripts/) | 乗り物、甲板、着艦、運用端末などの Bedrock スクリプト |
| [src/templates](../src/templates/) | 艦艇と航空機のベースになる BP・RP の定義、モデル、テクスチャ、音声 |
| [tools](../tools/) | モデル生成、素材の統合、パッケージ作成、プレビュー描画 |
| [tests](../tests/) | 配布ファイルの検査と、模擬ワールドで動かす JavaScript テスト |
| [dist](../dist/) | インポート用の潜航版と水上版 |
| [docs/images](images/) | 公開用のモデル画像 |

## 環境

動作確認した環境は macOS、Python 3.12、Pillow 13.0、NumPy 2.3、Node.js 22、FFmpeg 8 です。テストには `node`、`python3`、`unzip`、音声の生成と検査には `ffmpeg` が必要です。日本語の描画に macOS のヒラギノ角ゴシック W6 を使用します。Linux 向けのフォント候補は Noto Sans CJK Bold と DejaVu Sans Bold です。

```sh
git clone https://github.com/kiriem/mcbe-shiranami-addon.git
cd mcbe-shiranami-addon
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## 生成する

```sh
python3 tools/joint.py
python3 tests/test_joint.py
```

ビルドすると `dist/` の2ファイルが更新されます。既存の配布版と比較するときは先に別の場所にコピーしてください。過去のアドオンのダウンロードは不要です。

1. [project.py](../tools/project.py) がテンプレートを読み込み、水上版には専用の潜水艦設定を適用します。
2. [joint.py](../tools/joint.py) が共通データをまとめ、各モデル、運用端末、アイテム、音声を組み込みます。`src/scripts` 内の `__DIVE__` と `__VERSION__` はビルド時に置換します。
3. 船と航空機の縮尺を適用し、搭載艇を組み込みます。各版の BP と RP を1つの `.mcaddon` に格納します。

テンプレートは統合前の入力です。Minecraft には `dist/` の完成版を読み込んでください。アイコン生成に使う中間画像は `build/icons/` に作られます。音声コンテナの識別子やフォントの違いで、再生成したファイルのハッシュが変わることがあります。

## 検証する

`python3 tests/test_joint.py` だけでも、同梱した2版を検査できます。全モデルの寸法、座席、UV、可動部、翻訳と音声の参照、9隻の甲板歩行、着艦、搭載艇、滑走離陸、積載、エンジン音のつなぎ目を確認します。

[比較用データ](../tests/fixtures/v2.6.json) には v2.6.1 と v2.6.0 のエンティティ定義のハッシュ、モデル寸法、ボーンの回転中心と形状ハッシュを記録しています。ゲーム内の挙動を意図的に変える場合は、旧版との差分とテストの期待値を確認してください。

## 画像を更新する

```sh
python3 tools/joint_gallery.py --all
python3 tools/joint.py
python3 tools/inspection.py
python3 tools/preview_coast.py
python3 tools/preview_tender.py
python3 tools/preview_joint.py
python3 tools/preview_cic.py
```

新旧比較の画像だけは旧版が必要です。手元に v2.6.1 がある場合は、`python3 tools/preview_refit.py /path/to/Realship-Joint-v2.6.1.mcaddon` で再生成できます。

## 公開前の実機チェック

- 旧版を使っているワールドはコピーして更新し、BP と RP の版、設置済みの乗り物の外観を確認します。
- スマートフォンで操舵、下船、甲板歩行、ヘリの着艦と再搭乗を試します。
- 両版で動作を比べ、複数の乗り物が近くにあるときの描画負荷やエンジン音を確認します。
