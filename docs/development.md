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

### v2.9 の着岸と遠景

[甲板の形状](../src/scripts/deck.js) から船体の中央とカメラの高さを求め、[運用端末](../src/scripts/joint.js) で上空視点と潜望鏡を切り替えます。[Camera の 1.x API](https://learn.microsoft.com/ja-jp/minecraft/creator/priorscriptapi/minecraft/server-1xx/camera?view=minecraft-bedrock-stable) を使い、下船・乗り換え時に解除します。[自由カメラでの入力](https://learn.microsoft.com/en-us/minecraft/creator/documents/cameracommandintroduction?view=minecraft-bedrock-stable) は操船に使います。

船首の固定中は、上空視点を開いた操舵者と船の組み合わせごとに方角を記録します。毎ティック、カメラの中心を求める前に操舵者と船体の水平角を確認し、ずれた場合だけ補正します。[操船処理](../src/scripts/sailing.js) は固定した方角に前進させ、潜水艦の上下方向には従来どおり視線の傾きを使います。[運用端末のテスト](../tests/test_joint.mjs) では補正後に角度をずらし、方角の復元と解除を検証します。

[horizon.py](../tools/horizon.py) は完成した9隻の外板や艦橋を使って遠景用モデルを生成し、[描画コントローラー](https://learn.microsoft.com/en-us/minecraft/creator/documents/animations/animationrendercontroller?view=minecraft-bedrock-stable) で船ごとの形状とテクスチャを選びます。[horizon.js](../src/scripts/horizon.js) は船の位置と向きを記録し、プレイヤーの近くに置いた一時的なエンティティから [座標を変換](https://wiki.bedrock.dev/entities/coordinate-space-conversion) して元の位置に描画します。停船中の艦を記憶するのは範囲内にいる間だけです。ワールド内のブロックや [描画・シミュレーション距離](https://learn.microsoft.com/en-us/minecraft/creator/documents/simulationrenderdistanceguide?view=minecraft-bedrock-stable) の設定は変更しません。

[模擬テスト](../tests/test_harbor.mjs) は配布ファイル内の座標式、方位、距離の切替、艦の消滅、表示の後始末、光の発生位置を検証します。Molang の座標式は JavaScript で評価しています。PE のレンダラーでの表示は実機で確認してください。

### v2.8 の航空機とエンジン音

[aviation.py](../tools/aviation.py) は6機の胴体・翼・回転部と共有テクスチャを生成します。[raptor.js](../src/scripts/raptor.js) に固定翼6機の飛行設定があります。C-2 と P-1 は、旧版から意図的に変更した物理設定を [専用の滑走テスト](../tests/test_raptor.mjs) で検証します。

[1.x の PlayerSoundOptions](https://learn.microsoft.com/en-us/minecraft/creator/priorscriptapi/minecraft/server-1xx/playersoundoptions?view=minecraft-bedrock-stable) に合わせ、[音声の生成](../tools/motors.py) と [再生タイミング](../src/scripts/engine.js) を分けています。[音のカテゴリと距離減衰](https://wiki.bedrock.dev/concepts/sounds) を考慮して搭乗者の UI 音を使い、消音時は [stopsound](https://learn.microsoft.com/en-us/minecraft/creator/commands/commands/stopsound?view=minecraft-bedrock-stable) でそのプレイヤーのモーター音だけを止めます。左右チャンネルの継ぎ目と再生タイミングは別々にテストします。

## 画像を更新する

```sh
python3 tools/joint_gallery.py --all
python3 tools/joint.py
python3 tools/inspection.py
python3 tools/preview_coast.py
python3 tools/preview_harbor.py
python3 tools/preview_tender.py
python3 tools/preview_joint.py
python3 tools/preview_cic.py
```

航空機の新旧比較は `python3 tools/preview_aviation.py /path/to/Realship-Joint-v2.7.1.mcaddon` で生成します。艦艇の新旧比較にも旧版が必要です。手元に v2.6.1 がある場合は、`python3 tools/preview_refit.py /path/to/Realship-Joint-v2.6.1.mcaddon` で再生成できます。

## 公開前の実機チェック

- 旧版を使っているワールドはコピーして更新し、BP と RP の版、設置済みの乗り物の外観を確認します。
- スマートフォンで操舵、下船、甲板歩行、ヘリの着艦と再搭乗を試します。
- 「あさづき」の一人称で水平線を確認し、上空視点で桟橋へ寄せます。旋回しても北が上、東が右で、ブロックの目地が傾かないことを確認します。「いずも」では船尾の見切れと、下船後に通常視点へ戻ることを確認します。
- 停船中と惰性航行中に「船首のずれを0°にする」を押し、指を離して数秒待ちます。「0.0°　固定中」が続き、前進しても船首と船尾が桟橋と平行に保たれることを確認します。「船首の固定を解除」、通常視点への切替、下船後の再搭乗をそれぞれ試し、再び旋回できることを確認します。
- 停船中の艦から約40、80、120、160ブロック離れてから戻り、表示の抜けや重複を確認します。
- 両版で動作を比べ、複数の乗り物が近くにあるときの描画負荷やエンジン音を確認します。
