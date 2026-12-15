# しらなみ統合版 2.8　外観と参考写真

[README](../README.md) ｜ [操作ガイド](guide.md) ｜ [ビルドとテスト](development.md)

ゲーム内で選べる25種と、あたご・いずもから降ろせる搭載艇を対象にしました。各行のリンクは造形の参考にした外観写真です。細部には同型の別個体や類似車の特徴も取り入れています。画像をテクスチャに転用せず、形状と図柄はコードで作りました。

## v2.8 航空アップデート

![固定翼機の改修前後](images/aviation-comparison.jpg)

C-2 の太い胴体と高い主翼、P-1 の細長い胴体と低い主翼を描き分けました。全長に対する全幅と全高の比率は、[航空自衛隊の C-2](https://www.mod.go.jp/asdf/equipment/yusouki/C-2/) と [海上自衛隊の P-1](https://www.mod.go.jp/msdf/equipment/aircraft/patrol/p-1/) の公表寸法を目安に調整しています。

![回転翼機の改修前後](images/rotor-comparison.jpg)

SH-60K と MH225 は機首から尾部に向けて断面を変え、窓と乗降ステップを作り直しました。CH-47 は前後のローターを支える部分と丸窓、V-22 は翼端にある可動部の丸みが見どころです。F-22、F-15J、F-35B、T-4 も機首と垂直尾翼の段差を抑えました。

航空機の比較図は v2.7.1 と v2.8.1 のパックから描画し、同じ角度で各機体を枠に収めています。搭乗方法は [飛行機](guide.md#flight) と [ヘリ](guide.md#helicopter) をご覧ください。

## v2.7 艦艇の造形

![巡視船あさづきの新旧比較](images/asazuki-comparison.jpg)

## 艦艇と搭載艇

[あさづきの新旧比較と拡大図](images/asazuki-comparison.jpg) ｜ [新しい艦艇4隻の比較](images/ships-comparison.jpg) ｜ [全艦の四面図](images/ships.jpg) ｜ [搭載艇と収納位置](images/tender.jpg)

あさづきは[海上保安庁の全景](https://www.kaiho.mlit.go.jp/soubi-yosan/soubi/plh35%20asaduki.JPG)と[船首側の写真](https://stat.ameba.jp/user_images/20210909/17/yo1-chan/40/54/j/o5311354114998580770.jpg)で、舷側の文字と船橋の見え方を照合しました。MH225の着艦位置と、プレイヤーが歩くための甲板の幅を優先しています。格納庫は外観のみです。

| モデル | 今回の変更 | 参考写真 |
|---|---|---|
| あさづき PLH35 | 船首の反りと係船口、船名と番号、青い S 字章、船橋の前面、マストの筋交い、煙突の星章、艇架、格納庫、緑の飛行甲板を描き直しました。 | [海上保安庁](https://www.kaiho.mlit.go.jp/soubi-yosan/sentei/ship.html) |
| わかさ PL93 | 船側の青いマーク、艇を吊るす腕と滑車、煙突の開口、船橋の屋上灯、後部甲板の張り出しを調整しました。 | [乗りものニュース](https://trafficnews.jp/photo/124357) |
| しらせ | 前後の白いクレーン、船橋の小窓、黒いマスト、橙色の煙突と救命艇、青い縦長の扉、舷側通路を配置しました。 | [海上自衛隊](https://www.mod.go.jp/msdf/equipment/ships/agb/shirase/) |
| おおすみ | 後部甲板に十字線と二つの着艦標識を描き、片側に寄せた艦橋の後ろに管制室を設置。船尾扉の支点を水面寄りに下げました。 | [海上自衛隊](https://www.mod.go.jp/msdf/equipment/ships/lst/osumi/) |
| もがみ | 艦橋と格納庫の段差をならし、側壁の傾斜、細くなるマスト、横に長い窓と換気口を作りました。 | [海上自衛隊](https://www.mod.go.jp/msdf/equipment/ships/ffm/mogami/) |
| LCAC | 艇首の番号、ゴム製スカートの曲面、ファンの輪と保護枠、操縦室の屋根を造形しました。 | [海上自衛隊](https://www.mod.go.jp/msdf/equipment/ships/lcac/1-go/) |
| あたご | 左右の煙突まわりにルーバー、はしご、張り出しの支柱を追加。後部甲板に沿って網状の縁を設けました。 | [海上自衛隊](https://www.mod.go.jp/msdf/equipment/ships/ddg/atago/) |
| いずも | 艦橋下の支柱、煙突の横桟、飛行甲板の外側にある作業通路と手すりを加えました。 | [withnews](https://withnews.jp/article/f0190319001qq000000000000000W06k10101qq000018878A) |
| くろしお | おやしお型の外観を参考にセイルの根元、排水口の列、上面ハッチの陰影を追加。既存の船番号や尾部にはゲーム独自の意匠が残ります。 | [海上自衛隊](https://www.mod.go.jp/msdf/equipment/ships/ss/oyashio/) |
| 搭載艇 | 側面のつかみ綱、ハンドル、船尾のはしごを追加。母艦に格納した状態にも同じモデルを使います。 | [複合艇の写真](https://ameblo.jp/ichirizuka2199/entry-12908136176.html) |

![艦艇4隻の比較](images/ships-comparison.jpg)

## 航空機

[10機の四面図](images/aircraft.jpg) ｜ [ヘリの着艦状態](images/coast.jpg)

| モデル | 今回の変更 | 参考写真 |
|---|---|---|
| 海保 MH225 | ドアレール、足元のステップ、左右の張り出しの後端、機首の青い帯と灯火を調整しました。 | [海保 H225 の写真](https://www.scramble.nl/military-news/more-airbus-h225s-for-japab-coast-guard) |
| SH-60K | 胴体側面の通気口、脚の支柱、ドア取っ手と救助ホイストを追加しました。 | [海自厚木航空基地](https://www.mod.go.jp/msdf/atsugi/gallery/index_other.html) |
| P-1 | エンジン取付部の継ぎ目、乗降扉、翼後縁と下面の細いフェアリングを造形しました。 | [海自厚木航空基地](https://www.mod.go.jp/msdf/atsugi/gallery/index_r5.html) |
| CH-47 | 左右のタンクの丸みと色分け、丸窓の周囲、後部の盛り上がりと排気口を調整しました。 | [機体写真](https://thealiensnest.livedoor.blog/archives/8185814.html) |
| V-22 | エンジンカバーの上下を絞り、通気口を追加。既存の傾転軸に追従します。 | [Helicopassion](https://www.helicopassion.com/fr/03/v22-05.htm) |
| C-2 | エンジンの縁を円形に組み、吸気面、翼の後縁、貨物室の側扉を作りました。 | [航空自衛隊](https://www.mod.go.jp/asdf/photo/000204.html) |
| T-4 | 青い帯を機首から翼端に沿わせ、複座キャノピーの仕切りと尾部の配色を調整しました。 | [百里基地航空祭の写真](https://hikokikumo.net/AH-2024-17-hyakuri.htm) |
| F-22 | キャノピーの縁、背面パネルの継ぎ目、翼上の色分けと尾部の面を修正しました。 | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File%3ALockheed_Martin_F-22_Raptor_%2709-191_-_FF%27_%2827585274634%29.jpg) |
| F-35B | 機体側面と翼の境目、後部の円形の縁、尾翼の上端を造形しました。 | [DVIDS](https://www.dvidshub.net/image/8577702/rd-24-vmfa-242-performs-field-carrier-landing-practice-ie-shima-training-facility) |
| F-15J | 左右の吸気口に傾斜をつけ、背面の二つの丸い膨らみと尾翼の縁を追加しました。 | [飛行展示写真](https://www.flickr.com/photos/hitachi3_2c/30988127226) |

## 車両

[6台の四面図](images/vehicles.jpg)

| モデル | 今回の変更 | 参考写真 |
|---|---|---|
| 高機動車 | 幌の角、後ろの小窓、ドアのヒンジ、足掛けとけん引環を加えました。 | [陸自調査団](https://rikuzi-chousadan.com/soubihin/sourin/koukidou.html) |
| 大型輸送トラック | 荷台の幌の小窓、留め綱、後ろのあおりの金具、泥よけを加えました。 | [大型トラックの写真](https://ameblo.jp/rover-mini-1998/entry-12569799276.html) |
| 航空機牽引車 | 低い車体に合わせ、けん引ピン、灯火のバー、側面の整備用パネルを作りました。 | [空港牽引車の写真](https://www.imcdb.org/v001453394.html) |
| 航空燃料給油車 | 巻いたホース、金具、側面の収納箱、上面の通路を造形しました。 | [航空給油車の写真](https://trans5885.livedoor.blog/archives/443809.html) |
| 野外救急車 | 後部扉の窓、車体上部の灯火、屋根の縁を調整。ゲーム内の救護マークの色は従来どおりです。 | [救急車の写真](https://ameblo.jp/0749yoshi/entry-12900030359.html) |
| 水陸両用車 | 既存の六輪車体に前部の持ち手、側面の手すり、後部の丸い枠を追加。実在の特定車種とは異なる創作車です。 | [水陸両用の救助車両の例](https://tosonline.jp/news/20221129/00000005.html) |

[追加モデル18種類の一覧画像](images/gallery.jpg)

## プレビューの読み方

艦艇の比較図は v2.6.1 と v2.7.1 の配布パックを展開し、同じ角度と縮尺で描画しました。四面図は形の確認用に各モデルを枠に収め、水面下の部分も表示しています。ゲーム上の光の当たり方や遠距離での表示は端末によって異なります。
