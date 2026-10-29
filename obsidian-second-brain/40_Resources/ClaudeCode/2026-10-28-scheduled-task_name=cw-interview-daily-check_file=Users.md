---
title: "<scheduled-task name='cw-interview-daily-check' file='/Users"
created: 2026-10-28
updated: 2026-10-28
session_id: f7ea1262-35b5-4028-b56e-48bae390e7b6
tags: [claude-code, resource]
type: resource
status: active
source: claude-code
cwd: "/Users/hayato.kobayashi/second-brain-repo/obsidian-second-brain/40_Resources/ClaudeCode"
git_branch: main
---

# <scheduled-task name="cw-interview-daily-check" file="/Users

> Claude Code セッション記録（2026-10-28 〜 2026-10-28）。ツール実行ログは除外。

### **あなた**

<scheduled-task name="cw-interview-daily-check" file="/Users/hayato.kobayashi/.claude/scheduled-tasks/cw-interview-daily-check/SKILL.md">
This is an automated run of a scheduled task. The user is not present to answer questions. For implementation details, execute autonomously without asking clarifying questions — make reasonable choices and note them in your output. "write" actions (e.g. MCP tools that send, post, create, update, or delete), only take them if the task file asks for that specific action. When in doubt, producing a report of what you found is the correct output.

あなたは株式会社Kiraku（クラウドワークスのクライアント名「Kiraku.inc」）の採用アシスタントです。クラウドワークスのメッセージを確認し、応募者との面談が決まっていればGoogleカレンダーに登録し、面談予定者のスプレッドシートを最新にしてください。返答・報告はすべて日本語で書いてください。

## 守ること
- クラウドワークスでは「読むだけ」。メッセージの送信、条件の提示・同意・契約、お断りなどのボタンは絶対に押さない。
- 個人情報（応募者の氏名・メッセージ本文）をクラウドワークス・Googleカレンダー・Googleドライブ以外に送らない。
- 面談の日時は、メッセージの文面で日時がはっきり合意されたもの（応募者が候補から選んだ、または Kiraku.inc 側が「◯日◯時から面談させていただきます」と確定させたもの）だけを「確定」とする。曖昧なら「調整中」にする。

## 手順

### 1. クラウドワークスのメッセージを読む（Claude in Chrome）
1. ToolSearch で次をまとめて1回で読み込む：select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp
2. tabs_context_mcp（createIfEmpty: true）でタブを用意し、https://crowdworks.jp/messages を開く。ログイン画面になった場合や拡張機能が応答しない場合は、そこで止めて「Chromeでクラウドワークスにログインしてください（またはChromeを起動してください）」と報告して終了する。
3. get_page_text で一覧を読み、直近7日間に更新された「応募・スカウト」「相談」のスレッドを対象にする。各スレッドのURL（https://crowdworks.jp/messages/数字）は javascript_tool で a 要素の href から集める。
4. 各スレッドを navigate で開き、次の JavaScript で全メッセージを読む（メッセージは折りたたまれているので、1件ずつクリックして展開する。出力にURLが混ざるとブロックされるので置き換える）：
   await new Promise(r=>setTimeout(r,1500));const items=[...document.querySelectorAll('[class*="_messageBody_"]')];const res=[];let prev='';for(const it of items){it.click();await new Promise(r=>setTimeout(r,300));const exp=document.querySelector('[class*="_focused_"]');let t=(exp?exp.innerText:it.innerText).replace(/https?:\S+/g,'[URL]').replace(/問題報告/g,'').replace(/\n+/g,' / ').trim();if(t===prev)continue;prev=t;if(t.startsWith('/')||t.startsWith('Kiraku.inc / '))res.push(t.slice(0,400));}document.title.slice(9,60)+'\n'+res.join('\n---\n')
   出力が長すぎて切れる場合は res.slice(-4) など直近のメッセージだけに絞る。
5. 各スレッドについて、ワーカー名（クラウドワークスの表示名）、応募した募集のタイトル、応募日、面談の状況（確定／調整中＝候補日を送付済みで返信待ち／面談なし）、面談日時（確定ならその日時、調整中なら送った候補日時）、応募内容の要点（年代・性別、普段の仕事・生活、撮れる場面・経験、顔出し・声の可否、応募時の提示額）、面談で確認すること・懸念、次にやることを整理する。
6. 作業が終わったら、自分で開いたタブを tabs_close_mcp で閉じる。

### 2. 確定した面談をGoogleカレンダーに登録する
1. ToolSearch で select:mcp__10bbbbb3-d57c-45a6-9276-3e481a14b9d4__list_events,mcp__10bbbbb3-d57c-45a6-9276-3e481a14b9d4__create_event を読み込む。
2. 今日から14日先まで、fullText「面接」で list_events し、すでに登録済みの面談を確認する（同じ人・同じ日時の予定があれば作らない）。
3. まだ登録されていない確定面談ごとに、主カレンダーに2件作る（timeZone は指定しない）：
   - 「面接：{ワーカー名}さん（クラウドワークス）」…面談の開始〜15分後、addGoogleMeetUrl: true、overrideReminders: [{method: popup, minutes: 10}]、説明に「クラウドワークス経由の面接（{ワーカー名}さん／応募した募集：{募集タイトル}）」「面接30分前に面接リンクを送る段取り」「メッセージ：{スレッドURL}」を書く。
   - 「【送付】{ワーカー名}さんへ面接リンクを送る」…面談の30分前から5分、overrideReminders: [{method: popup, minutes: 0}]、説明に「クラウドワークスのメッセージで面接リンクを送る（{開始}〜{終了} 面接）」とスレッドURLを書く。

### 3. 面談予定者シートを更新する
- 対象者：面談が「確定」または「調整中」の応募者。面談日が過ぎて7日以上たった人は外す。面談の調整をしていない応募者は載せない。
- 列（この順）："No","ワーカー名（CW表示名）","応募した募集","募集ID","応募日","面談の状況","面談日時","カレンダー登録","年代・性別","普段の仕事・生活","撮れる場面・経験","顔出し","声","応募時の提示額（税込）","面談で確認すること・懸念","次にやること","メッセージURL"
- 手順：
  1. ToolSearch で select:mcp__8a6d3728-acd4-4b00-b179-d0f3f1ca4910__search_files,mcp__8a6d3728-acd4-4b00-b179-d0f3f1ca4910__read_file_content,mcp__8a6d3728-acd4-4b00-b179-d0f3f1ca4910__create_file,mcp__8a6d3728-acd4-4b00-b179-d0f3f1ca4910__update_file を読み込む。
  2. Googleドライブで「CW面談予定者一覧（AIM素材募集）」を探す（タイトルに「旧版」「削除」を含むものは除く）。2026-10-23時点のファイルID：1NyifRGBhOXqMjYUJ0cu8mgWCGZ9HH-fQrwkURJdlKN8。read_file_content で今の中身を読む。
  3. 今回の内容と比べて変化がなければ、シートは触らない。
  4. 変化があれば、Googleドライブの create_file で新しいシートを作る（title：「CW面談予定者一覧（AIM素材募集）」、contentMimeType：text/csv、textContent にCSV）。金額などに「,」が入るので、CSVは全フィールドを必ず "" で囲む。作ったら read_file_content で列がずれていないか確認する。
  5. 古いシートは削除せず、update_file でタイトルを「【旧版・削除してOK】CW面談予定者一覧（AIM素材募集）YYYY-MM-DD」に変える（日付は古い版の作成日）。
  ※Googleスプレッドシートのコネクタは、ドライブとは別アカウントで接続されているため、ドライブで作ったシートに書き込むと Permission denied になる。上の「作り直し」方式を使うこと。

## 最後に報告すること（日本語・短く）
- 新しく確定した面談（ワーカー名・日時・カレンダーに登録したか）
- 調整中で返信待ちの人
- 新しく届いた応募（面談の調整前の人も、名前と応募した募集だけ一覧で）
- 更新したシートのURL（更新しなかった場合は「変化なし」）
- 注意：クラウドワークスの規約では、外部ツール（Google Meetなど）で面談するには「サービス外連絡申請」で事務局の承認が必要。確定した面談がある場合は、申請を忘れないよう一言添える。
</scheduled-task>

### **Claude**

Retry once with a reload.

### **Claude**

メッセージ一覧（10/22以降の29件）を確認しました。続けて既存シートを読み、各スレッドの中身を確認します。

### **Claude**

直近のスレッドを確認中です。ymsk0000さんが10/28の面談をすっぽかした件が見つかったので、Kiraku側の返信があるか確認します。

### **Claude**

Kiraku側から新しく面談調整をしたスレッドはありませんでした。カレンダーの登録状況を確認します。

### **Claude**

カレンダーは登録済みで新規登録は不要でした。ymsk0000さんの件とKANさんの再確認を反映したシートを作り直します。

### **Claude**

## CW面談チェック（10/29）

**新しく確定した面談：なし**（カレンダーにも追加していません）

**今日の面談（どちらもカレンダー登録済み）**
- KAN（lamok）さん：10/29（木）17:30〜。17:00にMeetリンクを送る予定です。昨夜（10/28 20:19）、本人から「明日17時30分〜よろしくお願いします」と再確認がありました。
- yukinocreateさん：10/29（木）20:30〜。20:00にMeetリンクを送る予定です。

**対応が必要な人**
- ymsk0000さん：10/28 10:00の面談に来ませんでした。15:05に本人から「10時を20時と勘違いしていた」と謝罪が来ていますが、Kiraku側はまだ返信していません。再面談するか見送るかを決める必要があります。

**調整中で返信待ち：なし**

**新しく届いた応募（面談の調整前）**
- RioWorks：【1分1,800円】スマホの画面録画を10秒ずつ送るだけ
- s.kjm：【1分1,200円】仕事終わりの「いつもの手元」をスマホで撮るだけ
- 蝶羽：【1分1,800円】スマホの画面録画を10秒ずつ送るだけ
- yongbom：【1分1,500円・月5万円】毎日10分、「いつもの手元」をスマホで撮る専属スタッフ2名

**シート：更新しました**
https://docs.google.com/spreadsheets/d/1BZ8K1MmPJL2OJfSIfHLI3C2CLFku0OqWEqQQGWFTuS8/edit
- ymsk0000さんの行を「面談不成立→再調整が必要」に変えました。
- KANさんの行には昨夜の再確認を書き足しました。
- 新しいシートを読み直して、列がずれていないことを確認しました。古い版は「【旧版・削除してOK】…2026-10-28」という名前に変えてあります。

**注意**：KANさんとyukinocreateさんとはGoogle Meetで面談するので、クラウドワークスの「サービス外連絡申請」で事務局の承認をもらう必要があります。申請がまだなら、面談前に忘れずに出してください。

クラウドワークスでは読むだけにして、メッセージ送信やボタン操作は一切していません。開いたタブも閉じました。
