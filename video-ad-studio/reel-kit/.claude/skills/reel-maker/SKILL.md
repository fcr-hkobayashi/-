---
name: reel-maker
description: 縦型リール動画（1080x1920）を、このキットのテンプレートから作る。「リールを作って」「この型で動画を作って」「〇〇の話で1本作って」と頼まれたら使う。4つの型（もしもシミュレーション／物語のアニメ／作品の連打／持ち物が飛び出す）から選ぶ。毎回、利用者が細部を調整できる編集パネルを出す。
---

# リール制作キット

HyperFrames プロジェクトのひな形から、縦型のショート動画を作る。ひな形は4つ。**まず型を決める。**

| 型 | ひな形 | こんな動画 | 台本を書く場所 |
| --- | --- | --- | --- |
| もしもシミュレーション | `template/` | 3Dキャラの寸劇。章ラベル（あの日から○○後）・右上の数値・書類カード・字幕。30〜60秒 | `build.mjs` の `STORY` と `CARDS`、場面は `compositions/world.html` の `render(t)` |
| 物語のアニメ | `template-story/` | ナレーション（Macの読み上げ）で大げさな物語を語る。1〜2語ずつの極太字幕・巨大数字・スマホ画面や書類のカード・最後に商品。30〜90秒 | `build.mjs` の `SCENES`（1文＝1項目）。時間は読み上げの長さで自動で決まる |
| 作品の連打 | `template-showcase/` | 上に固定の見出し、作品を1〜1.5秒ずつ連打、最後に「あなたも」。BGMを入れるとビートで切り替わる。15〜25秒 | `build.mjs` の `HEADLINE`・`WORKS`・`BGM` |
| 持ち物が飛び出す | `template-popout/` | カメラに向かって歩く人の持ち物が、1つずつ画面いっぱいに飛び出す。話なし。10〜15秒。3Dキャラか、自分で撮った動画＋切り抜き写真 | `build.mjs` の `ITEMS`・`FOOTAGE`・`END` |

- 型が分からないときは、利用者に「どの参考動画に近いか」を聞く。
- `template-story` と `template-popout` の3Dは `shared/world.src.html`（場面の部品）から作られる。**`compositions/world.html` は直接書き換えない**。場面を足すときは `shared/world.src.html` の `SHOTS` に足す。
- 3Dの場面の部品（`shot`）: `night-walk-phone`（夜道でスマホ）/ `room-sit-phone`（部屋で座ってスマホ）/ `room-closeup`（顔の寄り）/ `room-sit-slump`（暗い部屋でうなだれる）/ `room-stand-letter`（立って書類を読む）/ `dusk-walk-letter`（歩いてポストで手紙）/ `street-walk`（街を歩く）/ `eve-pullback`（夕方、カメラが引いていく）/ `walk-toward`（カメラに向かって歩く）。時間帯は `look`: night / dusk / gray / eve / room。

元の見本は「もしSNSで悪口を書き続けたら」（42秒）。

## 最初に一度だけ

1. Node.js 18 以上と ffmpeg が入っているか確認する（`node -v`、`ffmpeg -version`）。無ければ入れ方を案内して止まる。
2. HyperFrames の公式スキルを入れる: `npx hyperframes skills update`。入ったら `/hyperframes` を読んでから作業する。
3. 効果音を用意する。`template/assets/sfx/` に `pop.mp3`、`whoosh.mp3`、`whoosh-short.mp3`、`impact-bass-1.mp3`、`key-press.mp3` と `CREDITS.md` が無ければ、手順2で入った media-use スキルの `audio/assets/sfx/` からコピーする（場所が分からなければ `find ~ -path "*media-use/audio/assets/sfx/pop.mp3" 2>/dev/null` で探す）。Pixabay ライセンスで商用利用できる素材。
4. 新しい話を作るときは、選んだ型のひな形を丸ごと複製して作業する（例: `cp -R template-story episodes/<短い名前>`）。ひな形本体は書き換えない。複製先は必ず `episodes/` の下にする（`shared/` を見つけるため）。
5. `index.html` と `compositions/` の中の html は `node build.mjs` で作られるファイル（`template/` の `world.html` だけは手書き）。無ければまず `node build.mjs` を実行する。

## 作り方の流れ

1. **話を決める。** テーマ・誰の話か・何を伝えたいかを利用者に確認する。決まっていなければ3案出して選んでもらう。
2. **台本データを書く。** `build.mjs` の先頭（`edit here` の中）を書き換える。もしもの型は `STORY`（タイトル、章、字幕、赤い場面の時間）と `CARDS`。章は5〜6個、全体は30〜60秒。字幕は1行12文字以内（84pxで1行に収まる長さ）。ほかの型は「型ごとの注意」を見る。
3. **3Dの場面を合わせる（もしもの型だけ）。** `compositions/world.html` の `render(t)` に、章ごとの場面（街／部屋、時間帯、キャラのポーズ、カメラ）が時刻で書いてある。章の時刻を変えたらここも合わせる。キャラのポーズは `pose()` の項目（walk、sit、phone、letter、head など）で作る。物語・飛び出しの型は `shot` の名前を書くだけで、時刻は build が合わせる。
4. **組み立てる。** `node build.mjs` で文字・カード・字幕・効果音が作り直される。
5. **チェックする。** `npx hyperframes check --json` でエラーをすべて直す。続けて `npx hyperframes snapshot --at <各章の真ん中の秒>` でコマを撮り、自分の目で確認する。キャラが切れていないか、カードや字幕に顔が隠れていないか、文字が読めるかを見る。
6. **編集パネルを出す（毎回必ず）。** 後述。
7. **書き出す。** `npx hyperframes render -q delivery -o <名前>.mp4`。利用者が調整した値があれば `--variables '<JSON>'` を付ける。
8. **音量を測る。** `ffmpeg -nostats -i <名前>.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"`。−16〜−14 LUFS に入っていれば触らない。外れていれば `-af volume=<差>dB` で合わせ、もう一度測る。測る前に音量をいじらない。

## 型ごとの注意

### 物語のアニメ（template-story）
- 1文ごとに `say`（字幕に出す文）を書く。読みが違うときだけ `read` を書く。`AI` などの読み方は `READ_FIX` で直す（Kyoko は「AI」を「アイ」と読む）。
- 字幕は自動で1〜2語ずつに分かれる。切れ目が変なときは `say` に「／」を入れて手で区切る。
- `card`（chat / mail / call / paper / app）、`big`（巨大数字）、`head`（章の見出し）、`tag`（名前ラベル）、`red`（赤くする語）、`keep`（カードを次の文まで残す）、`cont`（前の場面のまま続ける）。
- 声は macOS の `say`（初回だけ作り、文を変えたものだけ作り直す。`voice/` に保存）。速さは `VOICE.rate`。
- 商品は最後の1〜2文だけに出す。最初から売り込まない。

### 作品の連打（template-showcase）
- 本番は利用者の本物の作品（画像・画面録画）を `assets/works/` に入れて `WORKS` に並べる。入っている見本タイル（`html: "slides"` など）は「イメージ」なので、実績として出さない。
- `BGM` に音源を入れると、`node build.mjs` が `hyperframes beats` を自動で走らせて、ビートに切り替えを合わせる。音源の権利は利用者に確認する。BGMが無ければ `WORK_SEC` 秒ごと。
- 受講生や納品先の作品を使うときは、本人と納品先の許可を取るよう伝える。

### 持ち物が飛び出す（template-popout）
- 3D版: `ITEMS` に `kind`（phone / laptop / notebook / mug / card）と `lines`（画面やラベルの文字）、`size`（大きさ）を書く。
- 自分の動画版: `FOOTAGE` に縦動画（カメラに向かって歩く10〜15秒）、`ITEMS` に `src`（背景を消したPNG）と `from`（手の位置のpx）を書く。PNGは `npx hyperframes remove-background 写真.jpg -o assets/items/名前.png` で作る。
- 話は入れない。最後に一言だけ `END` を出す。

### 音量について
- BGMを入れない型（showcase・popout）は効果音だけなので、測ると −25〜−40 LUFS になる。これは正常。効果音だけを −14 LUFS まで上げるとうるさくなるので、BGMを付けない限り上げない。投稿時にアプリ内の音源を付けるよう伝える。

## 編集パネル（毎回必ず出す）

利用者が自分で細部を調整できるようにする。調整項目は `index.html` の `data-composition-variables` に定義済み（絵柄、顔の形、服・ズボン・髪・肌の色、パーカーのひも、輪郭線の太さ、歩く速さ、カメラの距離、明るさ、スマホ画面の明るさ、つらい場面の赤み、画面ふちの暗さ、章ラベルの色、字幕の大きさ、画質）。

- 会話の中に図やウィジェットを出せる環境なら、チャット内に編集パネルを出す。左にキャラのプレビュー、右に項目ごとのスライダー・色・切り替え、「この設定で書き出す」ボタンで設定の JSON を返してもらう。
- 出せない環境なら `npx hyperframes preview --background` で編集画面を開き、右上の「Variables」タブの場所と、各項目で何が変わるかを日本語で説明する。
- 新しく調整したい要素が出てきたら、変数として追加し、パネルにも足す。

## 守ること

- **他人の作品をまねない。** 参考にしてよいのは「型」（章立て、数字の見せ方、カードの使い方）だけ。他人の台本・シリーズ名・キャラ・画面デザインはそのまま使わない。キャラは有名なアニメやゲームのキャラに似せない。
- **実在の人物にしない。** 登場人物は架空にする。
- **お金・法律・医療の数字は「一例」と明記する。** 仕事で出す前に専門家の確認が必要だと利用者に伝える。
- **BGM は入っていない。** 投稿時にアプリ内の音源を付けるよう伝える。音は数値で測っただけで、耳で聞いていないことも伝える。
- **報告は正直に。** できていないこと、確認していないことは、そのまま書く。

## よくある直し方

| 言われたこと | 直す場所 |
| --- | --- |
| キャラが切れる・隠れる | `world.html` の各場面の `aim(...)`（カメラ位置と見る点）。見る点の高さを上げるとキャラは画面の下に下がる |
| 光が強い・白飛び | `LOOKS`（時間帯ごとの明るさ）、スマホは `phoneGlow` 変数 |
| 輪郭線が太い・浮く | `outlineWidth` 変数 |
| 服や小物の形が変 | `toyRig()` の中の該当パーツ |
| 文字が読めない | `build.mjs` の CSS（縁取り `-webkit-text-stroke`、大きさ） |
| 字幕のタイミング | `build.mjs` の `STORY.captions` の秒数 |

