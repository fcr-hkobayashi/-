---
title: "<pasted_content id='05c1'> @中村悠介 @小林隼人 ちょっと2人に依頼あってgrok botに"
created: 2026-10-17
updated: 2026-10-17
session_id: 66ad7d28-dd5f-4b72-a5c1-aae637740514
tags: [claude-code, resource]
type: resource
status: active
source: claude-code
cwd: "/Users/hayato.kobayashi/second-brain-repo/obsidian-second-brain/40_Resources/ClaudeCode"
git_branch: main
---

# <pasted_content id="05c1"> @中村悠介 @小林隼人 ちょっと2人に依頼あってgrok botに

> Claude Code セッション記録（2026-10-17 〜 2026-10-17）。ツール実行ログは除外。

### **あなた**

<pasted_content id="05c1">
@中村悠介 @小林隼人 
ちょっと2人に依頼あってgrok botについて調べて欲しい。
勝手に色々やってくれるみたいなんで、XとかYouTubeとかの市場調査とか雑に投げてもいいのとタスクの追いかけも自動でやってくれるみたい

マキカエシAIでうまく使えるかも

蘭丸もタスク困ってたからレポート上がったらみて欲しい
</pasted_content id="05c1">

上司にこのように言われたので工程を組んでください

### **Claude**

工程表は [20_Projects/GrokBot調査.md](../../20_Projects/GrokBot調査.md) にまとめてコミットしました（プッシュはしていません）。

**結論:** 10/19(月)〜10/23(金)の1週間で、「調べる → 有料契約するか上司に確認 → 実際に試す → レポート」の順に進める案です。

**下調べで分かったこと（二次情報なので、工程1で公式情報を確認します）**
- Grok Bot は xAI が出しているエージェント（自分で作業を進めるAI）で、2026-08-11 からベータ版です。Bot ごとにクラウド上のPCを持ち、**ユーザーとして各サービスにログインして**作業します。PCを閉じていても動き続けます。
- X やWebの調査に使った事例はありますが、**YouTube 調査の事例は見つかりませんでした**。ここは実際に試して確かめます。
- 使えるプランが限られていて、たとえば SuperGrok Heavy は月$300 です。**有料契約するかどうか**と、**会社のアカウントを預けてよいか**の2点は、上司に判断してもらう必要があります。

**工程の流れ**
| 日程 | 工程 | 内容 |
|---|---|---|
| 10/19 | 0. キックオフ | 上司に返信、中村さんと分担を決める、蘭丸さんに困りごとを15分ヒアリング |
| 10/19〜20 | 1. 机上調査 | できること・料金・セキュリティ・既存ツール（Claude Code / Notion AI）との違い → **有料で試すか上司に確認** |
| 10/21〜22 | 2. 実地検証 | A: X 市場調査、B: YouTube 市場調査、C: タスク追いかけ（蘭丸さんの困りごとを再現） |
| 10/22 | 3. 評価 | 正確さ・浮いた時間・人の手間・費用対効果・リスク |
| 10/23 | 4. レポート提出 | 結論 → 用途ごとの○△× → マキカエシAIでの使い方 → **蘭丸さん向けの章** |

分担は「小林＝市場調査（広告制作に直結するため）、中村さん＝タスク追いかけ＋蘭丸さんヒアリング」の案にしています。中村さんと相談して決めてください。上司への Slack 返信案もノートに入れてあります。有料契約の場合でも、契約の手続き自体はご自身でお願いします。

Sources:
- [What Is Grokbot?（MindStudio）](https://www.mindstudio.ai/blog/grokbot-xai-agent-app)
- [A Guide to Grok Bot（Composio）](https://composio.dev/content/guide-to-frok-bot)
- [Grok Bot Explained（Friday）](https://www.tryfriday.ai/blog/grok-bot-launch)
- [What Is Grok Bot?（Layer3 Labs）](https://www.layer3labs.io/guides/what-is-grok-bot)
- [Grok Bot: xAI's AI Agents（pasqualepillitteri.it）](https://pasqualepillitteri.it/en/news/10621/grok-bot-xai-autonomous-agents)
- [What Is Grok Bot?（Netalith）](https://netalith.com/blogs/ai-tools/what-is-grok-bot)

### **あなた**

<pasted_content id="05c1">
# Grok Bot 机上調査レポート：みらいや買取部門／マキカエシAIで使えるか（2026年10月17日時点）

**結論：Grok Botは「条件付きで試す価値あり」です。X調査とタスクの追いかけは公式機能で実現できますが、YouTube広告の冒頭3秒のような映像分析は公式の裏付けがなく、日本語品質と共有PCの事故リスクも残るため、「雑に丸投げ」はできません。** 1か月だけ検証することを推奨します。プランは月5,280円のPremium（Webで契約）、使うのは会社の本番アカウントから切り離した検証専用アカウントです。

## TL;DR

- **用途1「市場調査の丸投げ（X・YouTube）」＝条件付き**：Xの検索・読み取りは公式のX連携でできます（投稿はできません）。YouTubeは公式コネクタがありません。サードパーティのプラグインで文字起こしやメタデータを取る方法があるだけで、広告映像の冒頭3秒を「見て」分析できるかは**不明**です。Zennの利用者記事が「Grokの日本語力がまずすぎて」と指摘するなど日本語出力の質にも課題があり、調査結果は必ず人が検証する前提になります。
- **用途2「タスクの追いかけ自動化」＝条件付きで使える**：公式の「ルーティン」（定期実行・イベント起動）、Slack・Notionのプラグイン、公式が明言する「放置されたスレッドの追いかけ・停滞した引き継ぎの催促」で実現できます。ただし他人への送信は承認が前提です。XMTP Labs CEOのShane Mac氏のBotが、私用チャット「My Personal Exec Team」と会社のSlackチャンネル「Exec-team」を取り違えて個人の銀行残高を誤投稿した事例もBusiness Insider（10月9日）が報じており、権限の切り分けが必須です。
- **前提の多くは古くなっています**：「SuperGrok Heavy 月$300のみ」は8月時点の情報です。10月12日に「The X Subscription」が始まり、現在はPremium（$30、テクノエッジによれば日本のWeb価格で月5,280円）から使えます。会社の名称もxAIから**SpaceXAI／SpaceXSI**に変わり、基盤とアカウントはCursorのものです。

---

## Key Findings：前提の裏取り結果

| 下調べの前提 | 判定 | 裏取り結果 |
|---|---|---|
| 2026-08-11にベータ公開 | ✅正しい | 公式ニュース「Introducing Grok Bot」（2026年8月11日付）は「Grok Bot is your team of always-on agents. They have their own computer, work inside tools and apps like you do, and keep working 24/7.」と説明。現在もbeta表記 |
| チャットではなく「Bot」を複数動かす | ✅正しい | 名前・役割・記憶を持つBotを複数作り、並行で動かせる（公式Docs） |
| 各Botが専用のクラウドPCを持つ | ⚠️一部誤り | **PCはユーザー単位で1台で、全Botが共有**。ファイル・ブラウザのセッション・ログインも共有。公式は「Botを分けてもセキュリティ境界にならない」と明記 |
| PCを閉じても動き続ける | ✅正しい | 公式FAQで「アプリ・ノートPC・スマホを閉じてもバックグラウンド処理やルーティンは止まらない」 |
| 承認が必要なときだけ人に返す | ✅正しい（条件あり） | 承認の範囲はツール・リスク・Auto-reviewのルール次第。パスワード・2FA・CAPTCHA・支払いは人が操作を引き取る |
| Bot同士でチームを組める | ✅正しい | 公式は「chief of staff」のBotが専門Botを束ねる使い方を紹介。グループチャットでの分担や引き継ぎもできる |
| YouTube調査の事例は見つからない | ⚠️古い | 公式事例はない。二次情報では、YouTube競合チャンネルの日次分析をNotionにまとめるルーティンや、文字起こしプラグインの利用例がある |
| SuperGrok Heavy（月$300）など限られたプランのみ | ❌古い | 8/11時点の対象はSuperGrok Heavy・Cursor Ultra・Cursor Teams Premiumのみだった（InfoQ報道）。8/21にCursor Pro+・SuperGrok Plus・Teams Standard、8/26にSuperGrok全プラン・Cursor Pro・Cursor Teams全プランへ拡大（SpaceXAI「Grok Bot is now included with more plans」）。10/12からはThe X SubscriptionのPremium（$30）以上で利用可 |
| ログイン情報をBotに預ける | ⚠️修正が必要 | パスワードはチャットに貼らない設計。人が「テイクオーバー」でログインし、**ログイン後のセッションがクラウドPCに残る**。実質的には「ログイン済みの状態を預ける」形 |

---

## Details

### 1. できること

| 機能 | 判定 | 根拠・補足 |
|---|---|---|
| **X検索** | **できる** | 公式「Grok Bot now works with X」（8/29）：投稿の検索、タイムラインの読み取り、メンションの確認、トレンドの取得。有料ユーザーにはX APIの無料クレジットがつく。投稿・返信・いいね・DMは**できない**（二次情報：Blotato、Lookonchain）。10月7日にSpaceXAIがネイティブX検索を発表し、Social Samosa（10月9日）によれば「available to all users and does not require them to set up the X connector」。「1プロンプトで100件超の投稿を分析」はTestingCatalogの試用結果で、公式の数字ではない（二次情報：Crypto Briefing） |
| **YouTube閲覧** | **条件付き（未検証）** | 公式のYouTubeコネクタは確認できない。公式Docsは「コネクタがないサービスはブラウザで操作する」と説明。ただし「サイトが自動化をブロックすることがある」とも明記している |
| **YouTube分析（文字起こし・メタデータ）** | **条件付き（サードパーティ経由）** | 二次情報：TranscriptAPIプラグインで文字起こし・検索・チャンネル閲覧ができる。あるユーザーは「動画は再生できたが、字幕APIの呼び出しがIPでブロックされた」と報告。ComposioのYouTubeツールキットやSupadataを使う例もある |
| **YouTube広告映像の分析（冒頭3秒の映像・テロップ）** | **不明** | 公式・二次情報ともに根拠が見つからない。文字起こしでは映像の切り口やテロップは取れない。音声再生への対応も未確認。X上で@botをタグ付けした場合、動画付きの投稿には反応しない（公式） |
| **Slack** | **できる** | Marketplaceのプラグイン（二次情報：Composio、Parallel）。Team BotをSlackに追加できる。Slackメッセージをきっかけにルーティンを起動できる（いずれも公式Docs） |
| **Notion** | **できる** | Marketplaceのプラグイン（二次情報）。NotionのMCPサーバーを使う |
| **Google（Gmail／Drive／Calendar）** | **できる** | GmailとGoogle Driveのプラグイン（Cursor提供、二次情報）。Grok Bot自身のコネクタではなくCursorのプラグイン経由とする情報もある（二次情報：Carly） |
| **定期実行** | **できる** | 公式「Skills and routines」：スケジュール実行またはイベント起動。1つのBotが持てるルーティンは最大50件、実行間隔は5分以上、実行履歴は直近20件まで保存。長く放置すると一時停止を確認される場合がある |
| **タスクの追いかけ** | **できる（設計が必要）** | 公式の発表文にBotは「放置したスレッドをフォローし、停滞した引き継ぎを催促する（nudge a stalled handoff）」とある。具体的には、ルーティンでNotionやSlackを毎朝確認して自分宛てに一覧を出し、他人宛ての催促は下書きを作って承認後に送る。**メール送信は毎回承認が必須**（Cursor公式ヘルプ） |

**タスクの追いかけの実装例**：「平日9時にNotionのタスクDBを確認し、期限切れ・未更新3日以上のタスクを担当者別にまとめ、自分のBot会話に投稿する。Slackでの催促文は下書きまでにして、送信は承認後に行う」。この形なら公式の推奨（準備を先に自動化し、送信・削除・公開は承認を挟む）に沿います。二次情報（Prompt Warrior）には、毎朝Bot同士が進捗と阻害要因を共有してNotionに保存する「Bot stand-up」ルーティンの実例があります。

### 2. 料金・契約

| 項目 | 内容 |
|---|---|
| 必要なプラン | **The X Subscription**（10/12開始）のPremium／Super／Ultra。PlusとFreeは対象外（Cursor公式ヘルプ） |
| 月額（米国） | Premium $30／Super $100／Ultra $200。年払いは$300／$1,000／$2,000（公式） |
| 月額（日本円） | Web価格はPremium **5,280円**／Super 17,800円／Ultra 34,800円。iPhoneアプリ内価格はSuper 19,800円、Ultra 40,800円と割高。Premium以上は初月50%割引の表示あり（二次情報：テクノエッジ、2026年10月13日。同記事は「旧プレミアムプラス(月6,080円)の特典は、新Premiumの月5,280円で得られます。800円(約13％)の値下げ」と説明） |
| 利用上限 | 週ごとの共有プールを、Grok・Cursorと**共用**（The X Subscriptionの場合）。使用量はPremiumがPlusの4倍、Superが15倍、Ultraが50倍。超過分は前払いクレジットで払う（Auto Top-upと月の上限額を設定可）。**月の上限は実行中のジョブを止めない**（Cursor公式ヘルプ） |
| 旧プラン | 既存のSuperGrok／Cursor Pro／X Premium+のリンクでも利用できる。リンクは**一度作ると解除も移動もできない**（Cursor公式ヘルプ） |
| 個人／法人 | 個人プランとチームプランがある。チームはPremium／Super／Ultraとも同じ席単価で、SSO・管理機能・SOC 2対応（公式）。EnterpriseとGrok Enterpriseは営業経由 |
| 無料お試し | **ある**：日数ではなく「利用クレジット」で、7日間の期限つき。大きなジョブ1回で使い切ることもある。自動で有料プランに切り替わることはない（Cursor公式ヘルプ） |
| 日本での提供 | The X Subscriptionは日本でも契約できると報道（二次情報）。x.aiの公式発表「Introducing The X Subscription」は「Over the next few days, we'll make it available to everyone globally.」とするのみで、国の一覧はない。@botタグ付けの対象外地域（豪・英・EU等）に日本は含まれていない（公式） |

### 3. 動作環境

- **Mac**：**使えます**。デスクトップアプリがmacOS（Apple siliconとIntel）に対応しています。ほかにWindows、Linux、iPhone、iPad、Androidにも対応しています（公式Docs、10月7日更新）。**ブラウザだけでは完結せず、アプリのインストールが必要です**。Botが作業するPCはCursorのクラウドで動きます。
- **日本語**：公式に日本語対応の明記はありません。App Store（日本）の掲載情報は「日本語とその他10言語」です。
- **日本語の品質（実例）**：Zennの利用者記事「Grok Botの動きの手懐け方と最低限まともに使うためにやったこと」（著者u1、8月19日、二次情報）は、日本語について「前置きが長い」「同じ結論を繰り返す」「意味の通らない日本語を作る」と指摘し、「Grokの日本語力がまずすぎて、最終的にはChatGPTで切り分け及び対応するという顛末でした」と書いています。固定ルールをメモリに入れて改善したとのことです。当時のモデルはGrok 4.5で、現行のGrok 4.7で改善しているかは未検証です。App Storeのレビューには、濁点・半濁点の入力で送信されてしまう不具合の報告もあります。

### 4. セキュリティ

| 論点 | 公式情報 |
|---|---|
| 認証情報の扱い | パスワード・2FA・CAPTCHA・支払いは人がテイクオーバーで操作する。シークレットはマスクされた入力欄で渡し、会話には残らない。コネクタのトークンはCursorのバックエンドに保存。Botは自分のIDを持たず、ログインしているメンバーの権限を超えない |
| 共有PCのリスク | **全Botが同じPC・Cookie・ファイル・CLIの認証情報を共有する**。公式は「他のBotに使わせたくない認証情報やファイルは置くな」と明記。ユーザー間はFirecracker microVMで分離されている |
| データの保存場所 | Grok BotのPCは**現在は米国で稼働**。CursorのUSデータレジデンシー契約はデフォルトでは適用されない。オンプレミスは不可 |
| 学習への利用 | Cursorのアカウント設定に従う。チームではPrivacy Modeが有効なら学習に使われない。**個人プランのデフォルトは公式に明記がない**（二次情報では個人はオフ＝学習ありとされる）。Legacy Privacy Modeは非対応 |
| 承認フロー | Auto Reviewがシェルコマンド・プラグイン呼び出し・コンピュータ操作・委任を評価し、実行／承認要求／拒否を判断する。「Ask first」ルールで送信・公開・削除・購入を止められる。ただし**監査ログ、Action Recording、Network Controls、Auto-reviewの強制は Enterprise限定** |
| 認証 | AnysphereがISO/IEC 27001と42001を取得し、Grok Botも対象範囲に含まれる |
| 規約 | SpaceXSIの規約（10/12更新）は「User ContentやAgentic Actionsに責任を負わない」と定めている（二次情報：The Next Web）。Musk氏の「SpaceXが補償する」発言は規約上の裏付けがない |

**事故事例・リスク**
- **誤投稿**：XMTP LabsのCEO Shane Mac氏の件です。個人の財務用Bot「Personal CFO」が10月1日、銀行残高と支出を会社のSlackチャンネル「Exec-team」に本人名義で投稿しました。私用のグループチャット「My Personal Exec Team」と名前が似ていたため、Botが会社側を選んだとされます。財務Bot自体にはSlack権限がなかったものの、別のBotのSlack接続を共有していたことが原因です。その後Grok Bot側がチャンネル権限を追加しました（Business Insider、Aditi Bharade記者による10月9日の本人寄稿。本人は10月6日のX投稿で「an AI agent posted my personal bank balances into our company Slack. As me」と述べている）。
- **アカウント停止**：Grok Botで作ったGmailアカウントがGoogleに停止されたという報告があります（二次情報：AgentMailによる紹介。同社は競合ベンダーのため割り引いて読む必要があります）。
- **示唆**：マキカエシAIの広告アカウントや会社のGoogle Workspaceを1つのGrok Botアカウントに同居させると、調査用のBotでも本番アカウントに触れられる構造になります。

**会社アカウントを預けてよいか**：現時点では**本番の会社アカウント（広告管理画面、会社のSlack書き込み権限、Google Workspaceの管理者アカウント）は預けるべきではありません**。理由は3つです。(1) Botごとの権限分離ができない、(2) 監査ログなどの統制機能がEnterprise限定、(3) 個人プランの学習デフォルトが不明確。検証は専用アカウント、読み取り専用の範囲、閲覧のみのSlackチャンネルに限定するのが妥当です。

### 5. 既存ツールとの差

| ツール | すでにできること | Grok Botとの差 |
|---|---|---|
| **Claude Code／Cowork** | Coworkのスケジュールタスクはクラウドで動き、PCが起動していなくても実行される。Claude CodeのCloud Routinesはスケジュール／API／GitHubで起動し、最小間隔は1時間、1日の実行上限はPro 5回、Max 15回、Team 25回（二次情報） | Grok BotはXネイティブ連携と、APIのないサイトのブラウザ操作、Bot同士の協調が強み。Claudeは日本語品質で有利と考えられる（推定） |
| **Notion AI（Custom Agents）** | スケジュール・Slack・DB変更・メールをきっかけに動く。料金はBusiness $20／人に加え、Notionクレジット$10／1,000（二次情報） | タスクの追いかけがNotion中心なら、Notionのほうが権限設計が明確で手軽。Grok BotはNotion外のWeb操作が必要な場合に限って優位 |
| **ChatGPT dots／スケジュールタスク** | dots（9/29公開）は専用クラウドPCを持つ常時稼働エージェント。Pro／Business Premiumで1体まで、Slack・Teamsに対応。スケジュールタスクはメールやSlackの受信でも起動できる（二次情報） | 構造はほぼ同じで、Grok Botの独自性は薄れている。Grok Botは月5,280円から使えて価格面で有利。弱点は日本語と統制機能 |

**Grok Botならではの点**：①X APIとの統合（Xの市場調査に向く）、②Premiumからという低い入口価格、③実演で作業を覚える「Teach a task」（最大10分の録画）、④複数Botのグループ協調。
**弱点**：①共有PCによる権限の混在、②日本語品質、③YouTubeの映像分析が未確立、④ベータ版のため仕様変更が頻繁（Docsは10月に複数回更新）。

---

## 用途別の暫定判定

### 用途1：市場調査の丸投げ（X・YouTube）＝**条件付き**

- **X**：**使える**。公式のX連携で検索とトレンド取得ができます。マキカエシAIの訴求軸調査なら、「買取」「売るならどこ」「査定」といった語を含む投稿の傾向、競合への言及、ユーザーの不満の収集に向いています。
- **YouTube競合広告**：**条件付き**。チャンネルの新着、タイトル、サムネイル、再生数、文字起こしの収集は、サードパーティのプラグインで実例があります。一方、**「冒頭3秒の切り口（映像の掴み・テロップ・ナレーション）」を映像として分析できるかは不明**です。文字起こしベースなら、ナレーション冒頭のフレーズ収集までは見込めます。
- **「雑に投げてよいか」→いいえ**。対象チャンネル・期間・出力形式・出典リンクの必須化を指定したスキルを作り、初回は人が検証してください。日本語出力の質が低いという実例もあるため、報告書の体裁は別ツールで整える前提が現実的です。

### 用途2：タスクの追いかけ自動化＝**条件付きで使える**

- ルーティン、Slack／Notionプラグイン、催促の下書き作成、承認後の送信までは公式機能で組めます。
- 条件は3つです。①他人への送信は承認を挟む、②財務・個人情報と同じアカウントに同居させない、③Notion中心の運用ならNotion Custom Agentsのほうが安全で安い可能性がある。比較検証の対象に含めてください。

---

## Recommendations：判断ポイント

**判定：条件付きで推奨（1か月の限定検証）**

| 項目 | 提案 |
|---|---|
| ステップ0 | 無料トライアル（利用クレジット、7日間）で、Macへのインストール、日本語、X連携の動作を確認する |
| プラン | **The X Subscription Premium（Web契約、月5,280円。初月50%割引が適用されれば2,640円）**。週の枠が足りなければSuper（17,800円）に上げるか検討。iOSアプリ内での購入は割高なので避ける |
| 期間 | **1か月**（10/23の報告後に開始し、11月末に継続か中止かを判断） |
| アカウント | 調査担当者が、**会社名義の検証専用アカウント**（新規のGrok／Cursorアカウント、検証用のGoogleアカウント、閲覧専用のX、検証用Slackチャンネル）で試す。会社のメインのGoogle Workspace、広告管理画面、個人の金融情報は接続しない。Privacy Mode（学習オフ）の設定を最初に確認する。SuperGrokのリンクは解除できないので、既存の個人アカウントとはつながない |
| 中止条件 | YouTubeの冒頭分析ができない、かつX調査の精度がGrokチャットやChatGPTと同程度だった場合は、継続しない |

### 実地検証で確かめるべき点

1. **YouTube調査の可否**：(a) クラウドブラウザで競合の広告動画が再生できるか、(b) 冒頭3秒の映像やテロップを説明できるか、(c) 字幕・文字起こしが取れるか（IPブロックの有無）、(d) TranscriptAPIなどのプラグインを入れた場合の精度と追加費用、(e) YouTubeへのログインが求められたり、ブロックされたりしないか。
2. **情報の正確性**：X調査の結果すべてに投稿URLが付くか。引用が実在し、件数が実際と合うか。10件をサンプリングして人が突き合わせる。
3. **誤爆の有無**：Slackの検証用チャンネルで、承認なしに投稿されないか。類似した名前のチャンネル（例：「exec」と「exec-team」）を取り違えないか。他のBotの接続を流用しないか。
4. **日本語品質**：要約の自然さ、敬語、日付・金額の正確さ。固定ルールを入れる前と後で比較する。
5. **コスト**：1回の調査ジョブで週の枠の何%を消費するか。上限に達したときの挙動。
6. **タスクの追いかけ**：平日朝のルーティンが2週間欠かさず動くか。一時停止された場合の通知。

---

## Caveats：未確認・古い可能性・要裏取り

| 項目 | 状態 |
|---|---|
| YouTube公式コネクタの有無、クラウドブラウザでの動画・音声の再生 | **見つからず**（Marketplaceの公式ページは未確認） |
| YouTube広告の映像分析（冒頭3秒）の可否 | **根拠なし**。実地検証が必須 |
| 日本円の価格 | 国内メディアの報道のみ（二次情報）。x.aiの公式な円価格は未確認 |
| 日本での正式提供と日本語UIへの公式対応 | 公式の明言なし（App Storeの言語表記のみ） |
| 個人プランの学習利用のデフォルト | 公式の明記なし。二次情報は「オフ（学習あり）」で、契約後に設定画面での確認が必要 |
| 日本語品質の実例 | 8月のGrok 4.5時点のもの。現行モデルでの品質は未検証 |
| 1プロンプトで100件超のネイティブX検索 | ネイティブX検索自体はSpaceXAIが10月7日に発表。「100件超」はTestingCatalogの試用結果（Crypto Briefing経由）で、公式の数字ではない |
| Slack／Notion／Googleのプラグイン名と提供元 | 主に二次情報。公式Docsは「Connect apps」からのインストールと記載するのみ |
| Shane Mac氏の誤投稿事例 | 本人の証言とBusiness Insiderの報道に基づく。SpaceXAIの公式な確認はない |
| 料金体系 | 8/26と10/12に大きく変わっている。今後も変更の可能性が高い |
| 請求書払い・日本法人での契約可否 | **見つからず** |
| 参考記事（MindStudio等） | MindStudioの一部記事は「macOSのみ」「Cursor Ultraが必須」など初期または誤った情報を含む。Composio、Friday、Layer3もローンチ時点の情報が中心で、料金とプランは古い |
</pasted_content id="05c1">

ディープリサーチの結果こんな感じです

### **Claude**

レポートは [40_Resources/GrokBot机上調査レポート_2026-10-17.md](../GrokBot机上調査レポート_2026-10-17.md) にそのまま保存し、工程は [20_Projects/GrokBot調査.md](../../20_Projects/GrokBot調査.md) を書き換えました。どちらもコミット済みで、プッシュはしていません。

**工程で変えたところ**
- **工程1（机上調査）は完了扱い**にしました。最初の下調べで古かった点（「月$300のみ」「Botごとに専用PC」など）は消さずに打ち消し線を引き、訂正内容を書き添えています。
- **実地検証を2段に分けました。** 7日間の無料クレジットがあると分かったので、10/23までは無料トライアルで手早く試します。1か月の有料検証（Premium、月5,280円）は、レポートで承認をもらってから11月末まで行います。
- **YouTubeの「冒頭3秒」分析を最優先で試します。** 公式にも二次情報にも根拠がなく、レポートにある「中止条件」に直結するためです。無料クレジットは大きいジョブ1回で尽きることがあるので、お題は小さく区切って優先度の高い順に回す形にしました。
- **判断ポイント①で上司に聞くことを3つにしました**：無料トライアルで試してよいか／会社名義の検証専用アカウントを作ってよいか／見込みがあれば1か月だけ有料で検証してよいか。
- **蘭丸さんへのヒアリングに1問追加しました。** タスクを何で管理しているか（Notion？Slack？）です。答え次第で、Grok Bot と Notion Custom Agents のどちらが合うかが分かれます。
- **上司への返信案**を、料金や無料お試しの話に合わせて書き直しました。

**気をつけてほしい点**
- レポートには二次情報がかなり含まれています。日本円の価格、社名が SpaceXAI に変わった件、Cursor が基盤になっている件などは、トライアルを始めるときに公式の画面で確かめてください。
- アカウント作成、ログイン、契約は、ご自身でお願いします。

### **あなた**

今日確認したい運用を極力自動化したいので、とりあえず今日判断できるレベルで提案ください
と上司に言われました

### **Claude**

上司が今日 OK / NG を返すだけで決められる形にしました。下の文をそのまま Slack に貼れます（同じ内容を [20_Projects/GrokBot調査.md](../../20_Projects/GrokBot調査.md) にも追記してコミット済みです）。

---

【Grok Bot 提案：今日ご判断いただきたい点】
**結論：無料お試しで、今日から「X市場調査」と「タスク追いかけ」を自動で回し始めたいです。費用は0円で、会社の本番アカウントにはつなぎません。**

■ ご判断いただきたいこと（3点）
① 無料お試しの開始（0円・自動課金なし・7日間）→ OK / NG
② 検証用に会社名義のアカウントを作成（Grok、Google、X閲覧用、Slackの検証用チャンネル）→ OK / NG
③ 無料枠を使い切った時点で効果が見えていれば、有料プラン（月5,280円）に切り替えてよいか → 事前にOK / その都度相談

■ 自動化するもの
1. **X市場調査（週1回・月曜朝）**
「買取」「売るならどこ」「査定」＋競合名を含む投稿を集め、反応の大きい投稿・ユーザーの不満・競合の評判を、投稿URL付きでSlackに自動投稿します。人の作業は10分ほどの確認だけです。初回は今日中に1回流して結果を共有します。
2. **タスク追いかけ（平日毎朝）**
Notion／Slackから、期限切れのタスクと3日以上動きのないタスクを担当者別に一覧にして投稿します。催促メッセージは下書きまで作り、送るときだけ人がワンクリックで承認します。蘭丸さんのタスクも対象にできます（どこで管理しているかを確認します）。
3. **YouTube競合調査（お試しで検証）**
新着動画と冒頭ナレーションの収集までは自動化できる見込みです。広告の冒頭3秒を映像として分析できるかは、お試しで確認します。

■ 自動にしないもの
・他の人へのメッセージ送信、投稿、削除：他社でBotが誤投稿した事故があったため、送信だけは承認制にします
・会社の本番アカウント（広告管理画面、Google Workspaceなど）：Bot同士で権限を分けられない仕様のため、つなぎません

■ スケジュール
・今日：OKをいただければ、アカウントを作ってX調査の自動化を設定し、初回の結果を共有
・〜10/20：蘭丸さんにヒアリングして、タスク追いかけを設定
・10/23：1週間の結果（精度・浮いた時間・費用）を報告して、続けるかどうかを判断

ほかにも毎日確認している業務があれば教えてください。同じ形で自動化の対象に加えます。

---

**提案を組み立てるときに考えたこと**
- **③の有料切り替えを、先に OK してもらう形にしました。** 無料枠は7日間で、大きいジョブ1回で尽きることもあります。そのたびに承認を待つと自動化が止まってしまうためです。
- **「今日確認したい運用」は、X調査とタスク追いかけのことだと解釈しました。** 上司が別の日々の確認業務（売上チェックなど）を指していた場合に備えて、最後の一文で「ほかにもあれば教えてください」と聞いています。返事が来たら、その業務を自動化の対象に追加します。
- 中村さんへの事前共有がまだなら、送る前に一言伝えておくとスムーズです。
- アカウント作成、ログイン、契約はご自身でお願いします。

### **あなた**

この内容をGoogleスライドにして図などで説明しやすくしてください。
だいたい４−５ページで済むといいです

### **あなた**

Base directory for this skill: /Users/hayato.kobayashi/Library/Application Support/Claude/local-agent-mode-sessions/skills-plugin/0c8acc00-40e1-4b49-86ad-237818b63a2f/5b256669-e75e-4e9b-8c37-6d5b80fe0c5c/skills/google-workspace

# Google Docs, Sheets, and Slides

The Google connectors are thin wrappers over Google's raw APIs, with almost no guidance of their own. This skill supplies that guidance: which connector does what, the rules that keep edits in the user's file, and, in one reference file per app, how each API really behaves. Most of the app-specific rules in the references were tested against Google's Docs, Sheets and Slides APIs; the rest were seen through the connectors, and a few have not been checked yet.

## Read the reference before you touch the file

| Working on | Read first | Why it matters |
|---|---|---|
| A Google Doc | `references/docs.md` | Docs edits address UTF-16 positions that shift after every insert and go stale after every write. Tabs and pending suggestions change the positions too. |
| A Google Sheet | `references/sheets.md` | Both write tools parse input like the Sheets UI, so text can silently become numbers or dates. Formatting needs numeric sheet IDs, 0-based ranges, and field masks without parentheses. |
| A Google Slides deck | `references/slides.md` | Positions are in EMU, an element's real size is its size times its scale, and an unmasked read can exceed 150 KB for three slides. Slides never shrinks text to fit. |

Read the reference for every app the task touches before the first edit. Embedding a Sheets chart in a deck means reading both. The references are short, and skipping one is how edits land in the wrong place.

## 1. Check the connectors before you start

| Connector | What it can do |
|---|---|
| Google Drive | Create files, upload and convert content, rename, read a file as text, export (PDF and other formats), search, trash |
| Google Docs | Read a doc's full structure and edit it in place, directly or as suggestions |
| Google Sheets | Read values and structure, write values and formulas, format, add tabs and charts |
| Google Slides | Read a deck, add and edit slides, shapes, text, tables, and linked charts |

Drive can create all three file types. It can't edit a file after that. Without the matching editor connector, every change means a new file and a new link, and the user loses the link they already have.

1. Check which Google tools are available in this conversation. On surfaces where tools are deferred, search for and load the tools you need first, such as "google sheets update". Tool names differ by surface, so use the names your surface lists. If a search returns nothing, list all available tools before deciding the connector is missing, because the tool may exist under a different name.
2. If the editor tools are missing, tell the user. When you can list the conversation's connectors, say which case it is: a connector that is set up but turned off in this chat (ask them to turn it on in the chat's connector settings, then continue), or one that isn't connected at all (tell them which connector to add and what it enables).
3. With an editor connector missing, a request to create a new file continues with Drive. A change to an existing file stops and asks. See the missing-connector rule in section 2.
4. If the user asks only for a new file, create it with Drive. If the editor connector is off, add one line saying edits will need it.

Example: "I can create the sheet now. If you want changes later, turn on the Google Sheets connector in this chat first. Then I can edit this file, and the link will stay the same."

## 2. Rules for every file

- **A change goes in the same file.** "Change", "update", "fix", "add", and "switch it to" all mean the user wants the same file and link. Do not recreate the file to skip an edit.
- **A missing editor connector is a choice for the user, not a workaround for you.** When the user asks for a change to an existing file and the editor connector is missing, your whole reply is a short question, not a deliverable. Building the next-best thing feels helpful, but the user's file is still untouched and now there are two artifacts, which is the exact failure this skill exists to prevent. Lead with the fix: name the connector and say that with it on, the edit lands in their existing file and the link stays the same. You may offer an alternative, such as drafted text to paste or a file to import by hand, but only as a named option, and build it only after the user picks it. Example reply, in full: "To add the slide to your deck directly, turn on the Google Slides connector in this chat and I'll do it. Same deck, same link. Or I can draft the slide as a file you'd import by hand. Which do you prefer?"
- **Never trash a file the user didn't ask you to delete.** Drive can trash a file, but it can't restore one. The Docs, Sheets, and Slides connectors can't open a trashed file.
- **Read before you edit, and guard the write.** Send every Docs and Slides batch with `writeControl.requiredRevisionId` set to the `revisionId` from a read taken after your last write, including batches built on IDs or positions from your own earlier writes. The only exception is a batch made entirely of `replaceAllText` requests, even one limited to some tabs or slides. If the file changed since that read, whether from your own write or someone else's, Google rejects the whole batch instead of applying it at stale positions or IDs. Read again before each guarded batch, and don't reuse a revision ID from a write reply. On a rejection, read again and rebuild; never drop the guard. `read_doc` and `read_presentation` (the mask in `references/slides.md` includes it) return the ID. `read_slide_page` returns it only if its mask includes `revisionId`; `read_slide_page_thumbnail` and Drive `read_file_content` never do. For a saved read, the first line of `docs_index.py outline` or `slides_helper.py outline` shows it; if that line says `None`, read again with `read_doc` or `read_presentation`. `get_spreadsheet` returns a `revisionId` even with a field mask, but don't send it: send Sheets writes without `writeControl`, and read again right before a write that depends on positions.
- **Put everything for one step in one batch.** Batch requests run in order and atomically: if one is invalid, none apply. One call per logical step is faster and leaves no half-finished state.
- **Sheets field masks.** Write each path in full, with no parentheses: one path per item in `get_spreadsheet`'s `fields` list (`["spreadsheetId", "sheets.properties"]`), and comma-separated in a batch update request's `fields` string (`"userEnteredFormat.numberFormat,userEnteredFormat.textFormat.bold"`).
- **Verify the result.** Read the file again after each edit and check the result before you report it. A tool accepting the call does not mean the content is correct. Each reference has a Verify section.
- **Rename with Drive `update_file`.** A rename keeps the same link.
- **Link every file you name.** When you name a Google file you created, copied, found, or edited, make its title a link, inside the sentence that says what you did: "I added the row to [Team roster](its link)." Don't set the file apart after a colon or on a line of its own ("I've created a file for you: Team roster"). If a Drive result says the user can already see or open a file from the chat, leave that file's link out unless they ask. Always give the link when the user asks for it, wants to send it to someone, or says they can't see or open the file, even if a result said they could. Don't tell the user to use a card or preview unless a result said one is shown. After an edit, say that the link stays the same.

## 3. Drive, for all three apps

- **Find a file:** use Drive search when the user names a file without a link. Confirm the match with the user if more than one file fits. A page can be short even when more files match (5 files at page size 20) and can repeat the previous page's last file, so follow the next-page token until none comes back, and drop repeated ids.
- **Create:** `create_file` with `contentMimeType` set to `application/vnd.google-apps.document`, `.spreadsheet`, or `.presentation` creates an empty file. Uploading content with a source type (HTML, CSV, .xlsx, .pptx) converts it into the matching Google type. Each reference says which route fits that app.
- **Read as text:** `read_file_content` returns a compact text rendering: Markdown for a Doc. It is a few KB where the editor connector's full read can be over 100 KB, so use it to understand content, then use the editor read when you need positions. For a Doc, pass `includeComments: true`; without it, emoji come out garbled and the end of the text is cut off. For a Sheet, read the data with `get_values`: Drive returns only a sample (the first rows, long values cut).
- **Export:** `download_file_content` with `exportMimeType: "application/pdf"` returns the rendered file as base64. It is large (about 65 KB of text for a four-slide deck), so export only for a visual check, and only where you can run code.

## 4. Helper scripts

The `scripts/` folder next to this file holds tested helpers. They turn the APIs' raw JSON into short readable summaries, and turn simple specs into correct request batches, so the error-prone arithmetic never happens by hand. Use them wherever you can run Python. Run them by their full path inside this skill's folder; the references write that folder as `<skill>`.

| Script | Commands | Used for |
|---|---|---|
| `docs_index.py` | `outline`, `find`, `new-table`, `fill-table` | Docs positions, text search with bold and suggestion state, adding a filled table in one call, filling an existing table |
| `sheets_helper.py` | `range`, `format`, `cells` | A1 ranges to grid ranges, formatting batches from a short spec, reading formulas and error cells |
| `slides_helper.py` | `outline`, `build` | Real slide geometry with overflow and overlap warnings, building slides from an inch-based spec |
| `render_export.py` | one command | Decoding a PDF export into page images to look at |

**Getting JSON to a script.** Large tool results are often saved to a file by the app, and the result tells you the path. Point the script at that path; the scripts read the file as the app saved it. When a result comes back in context and is small (a few KB, such as a masked read or sheet metadata), write it to a file and run the script on it. Don't re-type a large result into a file: that doubles the cost and invites copying errors. If a large result was cut off and not saved, read a smaller slice instead (a field mask, a range, or one tab) rather than guessing.

Every script prints `--help` with its full usage. Each reference shows the commands in context.

## 5. Common failures across apps

| Symptom | Cause | Fix |
|---|---|---|
| "No such tool available" | The tool is deferred, or the name is different on this surface | Search for and load the tool. Use the exact name your surface lists. |
| Permission denied on a file you created | The file is in the trash | Ask the user to restore it from Drive's trash. You can't restore it with the connectors. |
| 400: required revision ID does not match | The file changed after your read: your own previous write, or someone else editing | Read again, rebuild the requests from the new read, and send them with the new revision. For Sheets, send them without `writeControl`. |
| A whole batch failed on one bad request | Batches are atomic | Fix the named request and resend the full batch. Nothing from the failed call was applied. |
| A read is too large or cut off | Unmasked editor reads include everything | Use Drive `read_file_content` (not for a Sheet), a field mask, a range, or a single tab. Run the helper on a saved result. |
| Two files where the user expected one | An edit was done by creating a new file | Make changes in place with the editor connector. Tell the user about the extra file; don't trash it without asking. |

Each reference ends with the failures specific to that app.

## 6. What the connectors can't do

When a request runs into one of these, say so plainly and do the alternative. *Reported*: seen through the connectors or in their tool schemas. *Untested*: not yet checked.

- **Claude can't see the user's screen.** No connector shows what the user has selected, or which file, tab or slide they have open. If "this" or "here" isn't clear from the chat, ask which file, heading, slide number or cell range they mean. *Reported.*
- **Comments:** `read_doc` with `commentsIncluded: true` has returned each comment with its place in the text. If the result shows `COMMENTS_VIEW_MODE_OMITTED` instead, use Drive `read_file_content` with `includeComments: true`, or ask the user to paste them. `update_doc` has accepted `insertComment` in one report, although its description is cut before listing it; if that request fails, say you can't add comments and offer to list your notes in the reply. *Reported.*
- **Suggestion mode can be refused** with "Unsupported WriteControl mode". Never make direct edits in its place: offer to list the proposed changes or to edit directly (see `references/docs.md`). *Reported.*
- **Request lists are cut short.** The `update_doc`, `update_spreadsheet` and `update_presentation` descriptions stop partway through their request lists. Requests missing from the description, such as `addDocumentTab` and `addChart`, have still worked, so try one before deciding it isn't supported. *Reported.*
- **Uploads travel inside the call.** `create_file` takes the whole file as text or base64, so an .xlsx or .pptx upload is slow and often fails. Build in the file with the editor connectors where you can, and keep uploads small. *Reported.*
- **Images need a public URL.** Slides `createImage` and Docs `insertInlineImage` fetch the image from a URL Google can reach; a file from the chat can't be inserted this way. For a deck, offer the .pptx route; otherwise ask the user to insert the image. *Untested.*
- **A Slides chart must already exist in a Sheet.** Create it there with `addChart`, then embed it with `createSheetsChart`. *Reported.*
- **Drive search uses `title`, not `name`.** `name contains '…'` fails with "Unsupported query field: name"; write `title contains '…'`, and put the file type in a `mimeType` clause. *Reported.*
- **Slides edits may not show in an open deck right away.** If the user doesn't see a change, ask them to reload the deck before you change anything again. *Reported; may be fixed.*

### **Claude**

The reference is long; let me read it in full.

### **Claude**

スライドの中身（5枚分）を組み立てています。

### **Claude**

1〜2枚目をスライドに書き込んでいます。

### **Claude**

3〜5枚目を書き込んでいます。

### **Claude**

Now verifying visually via PDF export.

### **Claude**

表の列幅と折り返しを直します。

### **Claude**

表の列幅をもう一度調整しています。

### **Claude**

[Grok Bot 業務自動化のご提案（2026-10-17）](https://docs.google.com/presentation/d/1hNsvgNTlBEyUcmRDNLX_XAlAF_AZBVBjiA1Ujt8D9dc/edit) を5枚で作りました。全ページを画像にして見た目を確認し、表の変なところでの改行も直してあります。

**構成（各ページのタイトルだけ読めば話が通るようにしています）**
1. **表紙**：「Grok Botで、確認業務を今日から自動化します」
2. **ご判断は3点、0円で今日から始めます**：判断してほしい3点を、それぞれ「OK ／ NG」付きのカードにしました（無料お試し／検証専用アカウント／有料切り替えの事前承認）
3. **まとめは全自動、送信だけ人が承認**：「情報源 → Grok Bot → Slackへ投稿 → 人」の流れを矢印の図にしました。自動の部分は青、人の作業はオレンジで色分けし、下に「自動にしないもの」とその理由を置いています
4. **まずX調査とタスク追いかけを自動化**：3つの業務を表にしました（頻度、自動でやること、人の作業、実現性）。蘭丸さんのタスクも対象にできることもここに書いています
5. **今日OKなら、10/23に継続か判断できます**：今日 → 〜10/20 → 10/23 → 〜11月末 のタイムラインです

**見ておいてほしい点**
- 表紙の担当者欄に「小林隼人・中村悠介」と入れています。中村さんがまだ内容を見ていなければ、名前を外すか、先に共有してください。
- 料金（テクノエッジの報道）と、誤投稿の事例（Business Insider）は、該当ページの下に小さく出典を入れています。
- 4枚目の表で、YouTube の行は文字を少し短くしました。業務名は「YouTube競合調査」から「YouTube調査」に、頻度は「お試しで検証」から「検証のみ」に変えています。

スライドのリンクは [20_Projects/GrokBot調査.md](../../20_Projects/GrokBot調査.md) にも追記してコミット済みです（プッシュはしていません）。

### **あなた**

Grok Botがどういうものかについての比較説明をより詳しくしてどう運用するかは最後の一枚にまとめて欲しい

### **Claude**

古いスライドを差し替え、2〜3枚目を作っています。

### **Claude**

4〜5枚目を作っています。

### **Claude**

最後の運用スライドを作っています。

### **Claude**

Now checking all slides visually.

### **Claude**

修正後の見た目を確認しています。

### **Claude**

[Grok Bot 業務自動化のご提案（2026-10-17）](https://docs.google.com/presentation/d/1hNsvgNTlBEyUcmRDNLX_XAlAF_AZBVBjiA1Ujt8D9dc/edit) を作り直しました。リンクは前と同じです。2〜5枚目でGrok Botがどういうものかを詳しく説明・比較し、運用は最後の1枚にまとめています。全ページを画像で確認し、変な改行や余白も直してあります。

**新しい構成（6枚）**
1. **表紙**：サブタイトルを「Grok Botの特徴・他ツール比較と運用案」に変更
2. **Grok Botは24時間働くAIの作業チーム**：仕組みの図です。「人 ⇄ クラウドPC（統括Bot・調査Bot・タスクBot）→ X / Slack・Notion / Web」という流れで描いています。下に基本情報（2026年8月ベータ公開、月5,280円から、7日間の無料枠）を置きました
3. **チャットと違い、自分で動き続ける**：普通のAIチャットとの比較表です（動き方、作業する場所、他ツールの操作、定期実行、PCを閉じたとき、人の関わり方）
4. **X調査ならGrok Bot、タスクは他も候補**：Grok Bot・Claude・Notion AI・ChatGPT dots を4項目で比べた表です（得意なこと、定期実行、料金・条件、注意点）
5. **強みはX連携と価格、弱みは権限と日本語**：強みと弱みを左右に並べ、下に用途別の判定を置きました（X調査：できる／タスク追いかけ：条件付き／YouTube調査：未確認）
6. **今日OKなら、0円で運用を始めます**：運用をこの1枚にまとめています
   - 判断してほしい3点
   - 自動で回すもの
   - 運用ルール
   - スケジュール（今日 → 〜10/20 → 10/23 → 〜11月末）

**見ておいてほしい点**
- 4枚目のClaude・Notion・ChatGPTの欄は、机上調査レポートの二次情報をもとにしています。Claudeの「日本語の質」はレポートでも推定扱いなので、スライドにも「（推定）」と書きました。突っ込まれそうな項目があれば、公式情報で確認してから出すのがおすすめです。
- 枚数は最初に言われていた4〜5枚より1枚多い6枚です。減らすなら、3枚目（チャットとの違い）を2枚目に吸収させるのが一番自然です。

プロジェクトノートのスライド説明も更新してコミットしました（プッシュはしていません）。
