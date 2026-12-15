# しらなみ ｜ Shiranami Add-On

Minecraft 統合版・PE の海から空へ。巡視船「あさづき」の後部甲板にヘリを載せて出港し、沖で船を止めたら、そのまま上空から島を探せます。

**シングルプレイ向け**　艦艇 9 隻 ・ 航空機 10 機 ・ 車両 6 台 ＋ 母艦から降ろせる搭載艇

![あさづきに搭載した MH225 と、あたごに着艦した SH-60K のモデルプレビュー](docs/images/coast.jpg)

## ダウンロード

使うワールドに合わせて、**どちらか一方**の `.mcaddon` を選んでください。どちらにもビヘイビアーパック（BP）とリソースパック（RP）が入っています。

| ファイル | 統合版の最低バージョン設定 | 潜水艦「くろしお」 |
| --- | --- | --- |
| **[潜航版 v2.7.1 をダウンロード](https://github.com/kiriem/mcbe-shiranami-addon/raw/refs/heads/main/dist/Realship-Joint-v2.7.1.mcaddon)** | 1.21.130 | 潜航・浮上・潜望鏡 |
| [水上版 v2.7.0 をダウンロード](https://github.com/kiriem/mcbe-shiranami-addon/raw/refs/heads/main/dist/Realship-Joint-Surface-v2.7.0.mcaddon) | 1.21.110 | 水上航行のみ |

ファイル一覧は [dist](dist/) にあります。スマートフォンでファイルのページが表示されたら、ダウンロードを選んでから Minecraft で開きます。

## はじめての出港

1. 既存ワールドで試す場合は、先にコピーを作ります。ダウンロードしたファイルを Minecraft で開きます。
2. ワールド設定で同じ版の「しらなみ統合版 BP」と「しらなみ統合版 RP」を有効にします。旧版を使っていた場合は [更新手順](docs/guide.md#install) も確認してください。
3. クリエイティブで「あさづき」を検索し、広い海に設置します。中央付近から乗り込むと、持ち物に空きがあれば「運用端末」が手に入ります。
4. 船を止めて甲板に降り、端末から「後部甲板に MH225 を配置」→「後部甲板のヘリに搭乗」を選びます。

船は入力を離しても少し進みます。港では早めに減速し、甲板を歩くときは完全に停船してください。

## 遊び方

| 海・空・陸 | できること |
| --- | --- |
| [艦艇 9 隻](docs/images/ships.jpg) | 汽笛、甲板散歩、艦内見学、[搭載艇での移動](docs/images/tender.jpg) |
| [航空機 10 機](docs/images/aircraft.jpg) | ヘリの着艦、滑走離陸、[いずもの格納庫・リフト](docs/images/izumo.jpg)、T-4 の編隊飛行 |
| [車両 6 台](docs/images/vehicles.jpg) | 航空機の牽引・給油、車両の積み込み、沿岸基地と飛行場の設営 |

[操作ガイドと全25種のレシピ](docs/guide.md)　・　[全モデルの造形と参考写真](docs/models.md)　・　[ビルドとテスト](docs/development.md)

## v2.7 の外観改修

「あさづき」は船首の反り、船橋の窓、格子マスト、青い煙突の星章まで作り直しました。「しらせ」は前後のクレーンを、「おおすみ」は後部甲板と船尾扉を再現しています。

[あさづきの新旧比較](docs/images/asazuki-comparison.jpg)　・　[しらせ・おおすみ・もがみ・LCAC の新旧比較](docs/images/ships-comparison.jpg)

画像は配布モデルのプレビューです。造形はゲーム内の操作性に合わせて一部を簡略化しています。パックの構造と模擬ワールドでの動作を自動テストしています。実機でのインポート、タッチ操作、描画負荷は未確認です。

不具合の報告は [Issues](https://github.com/kiriem/mcbe-shiranami-addon/issues) へ。Minecraft のバージョン、端末、使用した版、乗り物の名前、再現手順があると確認しやすくなります。

---

Minecraft の非公式ファンプロジェクトです。Mojang Studios、Microsoft、実在の各機関による公式配布・公認作品ではありません。
