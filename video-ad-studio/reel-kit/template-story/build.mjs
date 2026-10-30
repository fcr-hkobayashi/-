// 型⑨「物語のアニメ」: a narrated, exaggerated short story on the kit's 3D stage.
// One SCENES entry = one narrated sentence. The narration is made with the Mac's own voice (say),
// and every timing (shots, captions, cards) follows the length of each spoken sentence.
// Edit the block below, then run `node build.mjs` (it re-voices only sentences that changed).
import { writeFileSync, readFileSync, existsSync, mkdirSync, readdirSync, unlinkSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";

const W = 1080, H = 1920;

// ================= edit here =================
const VOICE = { name: "Kyoko", rate: 230 };   // macOS voice and speed (words per minute)
const GAP = 0.28;                               // silence after each sentence (seconds)
const NOTE = "※この動画はフィクションです";        // always shown at the top left ("" to hide)
const READ_FIX = { AI: "エーアイ", ChatGPT: "チャットジーピーティー", YO: "ヨー" };   // how the voice should read these words
// say:   what is shown (captions); put ／ where a caption should break if the automatic split looks wrong.
// read:  what is spoken, when the reading differs (optional).
// shot:  night-walk-phone / room-sit-phone / room-closeup / room-sit-slump / room-stand-letter /
//        dusk-walk-letter / street-walk / eve-pullback / walk-toward      look: night / dusk / gray / eve / room
// red:   words to color red in the captions.  tag: a name label.  big: a huge number or word.
// head:  { eyebrow, title } a chapter heading at the top.  card: see CARD TYPES below (keep: N = stay on N more sentences).
// sfx:   a sound at the start.  cont: true = keep the previous shot running (no cut).
const SCENES = [
  { say: "AIに全部、丸投げした営業マンの話。", shot: "night-walk-phone", title: { eyebrow: "— 深夜2時の提案書 —", lines: ["AIに全部", "丸投げした営業マン"] }, red: ["丸投げ"] },
  { say: "佐藤健一、42歳。営業ひとすじ15年。", read: "さとうけんいち、42歳。営業ひとすじ、15年。", shot: "room-sit-phone", tag: "佐藤健一（42）" },
  { say: "AIのことは、よく知らなかった。", shot: "room-closeup", red: ["知らなかった"] },
  { say: "深夜2時。明日の提案書は、まだ白紙だった。", shot: "room-sit-slump", head: { eyebrow: "— 前日の夜 —", title: "提案書、白紙" }, big: "深夜 2:00", red: ["白紙"] },
  { say: "彼はAIに、ひと言だけ打った。", shot: "room-sit-phone", look: "room", card: { type: "chat", me: ["明日の提案書、", "全部いい感じにして"] }, keep: 1, sfx: "key-press" },
  { say: "そして、／そのまま／寝落ちした。", shot: "room-sit-slump", lamp: 0 },
  { say: "朝7時。提案書は、／もう取引先に／送られていた。", shot: "street-walk", look: "gray", head: { eyebrow: "— 翌朝 —", title: "送信済み" }, card: { type: "mail", from: "AIアシスタント", subject: "提案書を送信しました", body: "株式会社〇〇 社長さま　全40ページ", status: "送信済み" }, sfx: "notification", red: ["送られていた"] },
  { say: "全40ページ、／すべて／ラップ調だった。", read: "ぜん40ページ、すべてラップ調だった。", shot: "street-walk", look: "gray", card: { type: "paper", small: "株式会社〇〇 御中", title: "御社の課題、YO!", body: "コスト削減、チェケラ<br>売上アップ、間違いない" }, red: ["ラップ調"], sfx: "impact-bass-1" },
  { say: "昼。取引先の社長から、電話が鳴った。", shot: "dusk-walk-letter", look: "dusk", card: { type: "call", name: "取引先 社長", label: "着信中…" }, sfx: "notification" },
  { say: "最高だ。全社の資料、君に任せる。", shot: "room-stand-letter", card: { type: "paper", small: "辞令", title: "全社 資料担当を命ず", body: "佐藤健一 殿" }, red: ["君に任せる"], sfx: "pop" },
  { say: "それから佐藤は、毎晩ラップで資料を書いている。", shot: "night-walk-phone", big: "毎晩", red: ["毎晩"] },
  { say: "AIは、使い方を知らないと事故る。", shot: "eve-pullback", red: ["事故る"] },
  { say: "必要なAIだけ、人に教わろう。", shot: "eve-pullback", cont: true, end: { lines: ["必要なAIだけ、", "人に教わる。"], brand: "マキカエシAI", cta: "くわしくはプロフィールのリンクから" } },
  { say: "AIでやらかしたこと、ある？コメントで教えて。", shot: "eve-pullback", cont: true },
];
// CARD TYPES
//   chat:  { type: "chat", who?: "相手の名前", them?: ["相手の吹き出し"], me?: ["自分の吹き出し"] }
//   mail:  { type: "mail", from, subject, body, status }
//   call:  { type: "call", name, label }
//   paper: { type: "paper", small, title, body, amount?, note? }
//   app:   { type: "app", bar, label, amt, gap }
const LOOK_DEFAULTS = { hoodieColor: "#39507a", pantsColor: "#5a5f68", hairColor: "#3a2a20", faceShape: "square" };
// =============================================

const SFX_LEN = { "whoosh.mp3": 0.57, "whoosh-short.mp3": 0.57, "pop.mp3": 0.72, "impact-bass-1.mp3": 2.1, "key-press.mp3": 0.3, "chime.mp3": 2.5, "notification.mp3": 2.46 };

// ---------- 1. voice every sentence (cached by text) ----------
mkdirSync("voice", { recursive: true });
const dur = (f) => parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString());
let cursor = 0;
const S = SCENES.map((s, i) => {
  let text = (s.read || s.say).replace(/／/g, "");
  for (const [w, r] of Object.entries(READ_FIX)) text = text.split(w).join(r);
  const h = createHash("md5").update(`${VOICE.name}|${VOICE.rate}|${text}`).digest("hex").slice(0, 8);
  const wav = `voice/${String(i).padStart(2, "0")}-${h}.wav`;
  if (!existsSync(wav)) {
    const aiff = `voice/tmp-${h}.aiff`;
    execFileSync("say", ["-v", VOICE.name, "-r", String(VOICE.rate), "-o", aiff, text]);
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", aiff, "-ar", "48000", "-ac", "1", "-af", "loudnorm=I=-16:TP=-1.5", wav]);
    execFileSync("rm", ["-f", aiff]);
  }
  const d = dur(wav);
  const o = { ...s, i, wav, voiceDur: d, at: +cursor.toFixed(2), len: +(d + GAP).toFixed(2) };
  cursor += d + GAP;
  return o;
});
const DUR = +(cursor + 1.2).toFixed(2);   // hold the last frame a little
const used = new Set(S.map((s) => s.wav.slice(6)));
for (const f of readdirSync("voice")) if (!used.has(f)) unlinkSync("voice/" + f);   // drop old takes
S[S.length - 1].len = +(DUR - S[S.length - 1].at).toFixed(2);
const until = (s) => +(s.at + s.len).toFixed(2);

// ---------- 2. the 3D stage: one shot per sentence (cont: true keeps the previous shot running) ----------
const schedule = [];
for (const s of S) {
  const prev = schedule[schedule.length - 1];
  if (prev && s.cont) { prev.until = until(s); continue; }
  const { shot, look, lamp, x0, slump } = s;
  schedule.push({ at: s.at, until: until(s), shot: shot || "room-sit-phone", look, lamp, x0, slump });
}
const shared = ["../shared", "../../shared"].map((d) => d + "/world.src.html").find((f) => existsSync(f));
if (!shared) throw new Error("reel-kit/shared/world.src.html not found (keep this project inside reel-kit/ or reel-kit/episodes/)");
writeFileSync("compositions/world.html", readFileSync(shared, "utf8")
  .replace("/*@DUR*/42", String(DUR)).replace("/*@SCHEDULE*/[]", JSON.stringify(schedule)).replace("/*@ITEMS*/[]", "[]"));

// ---------- 3. captions: one or two words at a time, timed by their share of the sentence ----------
const seg = new Intl.Segmenter("ja", { granularity: "word" });
const PUNCT = /^[、。！？!?「」『』…・\s]+$/;
const SMALL = /^[ぁ-んー]{1,2}$/;                 // particles and endings stick to the word before them
function chunks(text) {
  // a "／" in the sentence is a hand-placed break: split exactly there
  if (/[／]/.test(text)) return text.split(/[／、。！？!?]/).map((x) => x.replace(/[「」『』…\s]/g, "")).filter(Boolean);
  const out = []; let cur = "";
  const parts = [...seg.segment(text)].map((x) => x.segment);
  parts.forEach((p, k) => {
    if (PUNCT.test(p)) { if (cur) out.push(cur), (cur = ""); return; }
    cur += p;
    const next = parts[k + 1] || "";
    const sticky = SMALL.test(next) || /^[\u4e00-\u9fff]$/.test(next) || /^[ぁ-ん]/.test(next) && cur.length < 6;
    if (cur.length >= 10 || (cur.length >= 4 && next && !sticky && !PUNCT.test(next))) { out.push(cur); cur = ""; }
  });
  if (cur) out.push(cur);
  // never leave a one-letter scrap on its own
  for (let k = out.length - 1; k > 0; k--) if (out[k].length <= 1) { out[k - 1] += out[k]; out.splice(k, 1); }
  return out;
}
const esc = (t) => t.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
function paint(chunk, red = []) {
  let h = esc(chunk);
  const pieces = [...new Set(red.flatMap((r) => [r, ...chunks(r)]))].filter((p) => p.length > 1).sort((a, b) => b.length - a.length);
  for (const piece of pieces) if (h.replace(/<b>.*?<\/b>/g, "").includes(piece)) h = h.replace(/<b>.*?<\/b>|[^<]+/g, (m) => (m.startsWith("<b>") ? m : m.split(piece).join(`<b>${piece}</b>`)));
  return h.replace(/<\/b><b>/g, "");
}
const caps = [];
for (const s of S) {
  const cs = chunks(s.say);
  const total = cs.reduce((a, c) => a + c.length, 0) || 1;
  let t = s.at + 0.05;
  cs.forEach((c, k) => {
    const d = (s.voiceDur - 0.1) * (c.length / total);
    caps.push({ id: `cap-${caps.length}`, at: +t.toFixed(2), d: +(k === cs.length - 1 ? until(s) - t - 0.02 : d).toFixed(2), html: paint(c, s.red) });
    t += d;
  });
}
const captions = `<template>
  <style>
    #root { position: absolute; inset: 0; }
    .cap { position: absolute; left: 0; top: 1240px; width: 1080px; text-align: center; }
    .cap span { display: inline-block; font-family: "Noto Sans JP", sans-serif; font-weight: 900; font-size: var(--cap-size, 112px); line-height: 1.2;
      color: #ffffff; -webkit-text-stroke: 18px #15110e; paint-order: stroke fill; white-space: nowrap; }
    .cap b { color: #ff5a4e; }
  </style>
  <div id="root" data-composition-id="captions" data-width="${W}" data-height="${H}">
${caps.map((c) => `    <div id="${c.id}" class="cap clip" data-start="${c.at}" data-duration="${c.d}"><span>${c.html}</span></div>`).join("\n")}
  </div>
  <script>
    (() => {
      const tl = gsap.timeline({ paused: true });
${caps.map((c) => `      tl.fromTo("#${c.id} span", { scale: 0.86, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.12, ease: "back.out(3)" }, ${c.at});`).join("\n")}
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
`;

// ---------- 4. the layer above: title, headings, name tags, big words, cards, end card ----------
function card(c) {
  if (c.type === "chat") return `<div class="phone"><div class="ph-bar">${c.who || "AIアシスタント"}</div><div class="ph-body">
      ${(c.them || []).map((l) => `<div class="bub them">${l}</div>`).join("")}${(c.me || []).length ? `<div class="bub me">${c.me.join("<br>")}</div>` : ""}</div></div>`;
  if (c.type === "mail") return `<div class="phone"><div class="ph-bar">メール</div><div class="ph-body mail">
      <div class="m-from">${c.from}</div><div class="m-sub">${c.subject}</div><div class="m-body">${c.body || ""}</div><div class="m-st">✓ ${c.status || "送信済み"}</div></div></div>`;
  if (c.type === "call") return `<div class="phone call"><div class="c-label">${c.label || "着信中…"}</div><div class="c-ava"></div><div class="c-name">${c.name}</div>
      <div class="c-btns"><span class="no"></span><span class="yes"></span></div></div>`;
  if (c.type === "app") return `<div class="app"><div class="app-bar">${c.bar}</div><div class="app-label">${c.label}</div><div class="app-amt">${c.amt}</div><div class="app-gap">${c.gap || ""}</div></div>`;
  return `<div class="paper">${c.small ? `<div class="p-small">${c.small}</div>` : ""}<div class="p-title">${c.title || ""}</div>${c.body ? `<div class="p-body">${c.body}</div>` : ""}${c.amount ? `<div class="p-amount">${c.amount}</div>` : ""}${c.note ? `<div class="p-note">${c.note}</div>` : ""}</div>`;
}
const els = [], anims = [], sfx = [];
S.forEach((s) => {
  const d = (until(s) - s.at).toFixed(2);
  if (s.title) {
    els.push(`    <div id="title-${s.i}" class="title clip" data-start="${s.at}" data-duration="${d}"><div class="eyebrow">${s.title.eyebrow || ""}</div>${s.title.lines.map((l, k) => `<div class="tl tl${k}">${l}</div>`).join("")}</div>`);
    anims.push(`tl.fromTo("#title-${s.i} .tl", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.35, stagger: 0.18, ease: "power3.out" }, ${s.at});`);
  }
  if (s.head) {
    els.push(`    <div id="head-${s.i}" class="head clip" data-start="${s.at}" data-duration="${d}"><div class="eyebrow">${s.head.eyebrow || ""}</div><div class="h">${s.head.title}</div></div>`);
    anims.push(`tl.fromTo("#head-${s.i}", { opacity: 0, y: -16 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, ${s.at});`);
  }
  if (s.tag) {
    els.push(`    <div id="tag-${s.i}" class="tag clip" data-start="${s.at}" data-duration="${d}"><span>${s.tag}</span></div>`);
    anims.push(`tl.fromTo("#tag-${s.i} span", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2.4)" }, ${(s.at + 0.2).toFixed(2)});`);
  }
  if (s.big) {
    els.push(`    <div id="big-${s.i}" class="big clip" data-start="${s.at}" data-duration="${d}"><span>${s.big}</span></div>`);
    anims.push(`tl.fromTo("#big-${s.i} span", { scale: 1.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "power4.out" }, ${(s.at + 0.1).toFixed(2)});`);
  }
  if (s.card) {
    const last = S[Math.min(S.length - 1, s.i + (s.keep || 0))];   // keep: stay on through the next N sentences
    els.push(`    <div id="card-${s.i}" class="card clip" data-start="${(s.at + 0.15).toFixed(2)}" data-duration="${(until(last) - s.at - 0.15).toFixed(2)}"><div class="card-in">${card(s.card)}</div></div>`);
    anims.push(`tl.fromTo("#card-${s.i} .card-in", { y: -120, opacity: 0, rotation: -2 }, { y: 0, opacity: 1, rotation: 0, duration: 0.45, ease: "back.out(1.6)" }, ${(s.at + 0.15).toFixed(2)});`);
  }
  if (s.end) {
    const ed = (DUR - s.at).toFixed(2);
    els.push(`    <div id="end-${s.i}" class="endcard clip" data-start="${s.at}" data-duration="${ed}"><div class="e-l">${s.end.lines.join("<br>")}</div>${s.end.brand ? `<div class="e-brand">${s.end.brand}</div>` : ""}${s.end.cta ? `<div class="e-cta">${s.end.cta}</div>` : ""}</div>`);
    anims.push(`tl.fromTo("#end-${s.i}", { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, ${s.at});`);
    sfx.push({ id: `sfx-end-${s.i}`, src: "chime.mp3", at: s.at, vol: 0.35 });
  }
  if (s.sfx) sfx.push({ id: `sfx-${s.i}`, src: `${s.sfx}.mp3`, at: s.at + 0.1, vol: s.sfx === "impact-bass-1" ? 0.5 : 0.4 });
});
const hud = `<template>
  <style>
    @font-face { font-family: "ReelMincho"; src: local("Hiragino Mincho ProN W6"), local("HiraMinProN-W6"); font-weight: 400 900; }
    #root { position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; color: #fff; }
    #hud-vig { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.55) 100%); opacity: var(--vig, 0.35); }
    #note { position: absolute; left: 60px; top: 284px; font-size: 28px; font-weight: 700; background: rgba(15,12,10,0.62); padding: 4px 14px; border-radius: 8px; }
    .stroke { -webkit-text-stroke: 12px rgba(20,16,12,0.9); paint-order: stroke fill; }
    .title { position: absolute; left: 0; top: 380px; width: 1080px; text-align: center; }
    .title .eyebrow, .head .eyebrow { font-family: "ReelMincho", serif; font-size: 40px; font-weight: 700; color: #f3ead8; -webkit-text-stroke: 8px rgba(20,16,12,0.85); paint-order: stroke fill; }
    .title .tl { font-family: "ReelMincho", serif; font-weight: 900; font-size: 104px; line-height: 1.2; -webkit-text-stroke: 16px rgba(20,16,12,0.9); paint-order: stroke fill; white-space: nowrap; }
    .title .tl1 { color: #ff5a4e; }
    .head { position: absolute; left: 0; top: 360px; width: 1080px; text-align: center; }
    .head .h { font-family: "ReelMincho", serif; font-weight: 900; font-size: 84px; -webkit-text-stroke: 14px rgba(20,16,12,0.9); paint-order: stroke fill; white-space: nowrap; }
    .tag { position: absolute; left: 0; top: 820px; width: 1080px; text-align: center; }
    .tag span { display: inline-block; background: #fff; color: #1f2328; font-size: 44px; font-weight: 700; padding: 8px 26px; border-radius: 14px; border: 4px solid #1f2328; }
    .big { position: absolute; left: 0; top: 560px; width: 1080px; text-align: center; }
    .big span { display: inline-block; font-family: "ReelMincho", serif; font-weight: 900; font-size: 190px; color: #ff5a4e; line-height: 1; -webkit-text-stroke: 20px rgba(20,16,12,0.92); paint-order: stroke fill; white-space: nowrap; }
    .card { position: absolute; left: 0; top: 520px; width: 1080px; display: flex; justify-content: center; }
    .card-in { width: 820px; }
    .paper { background: #f7f4ee; border-radius: 14px; padding: 34px 44px; color: #2a2522; box-shadow: 0 18px 40px rgba(0,0,0,0.45); text-align: center; }
    .p-small { font-size: 32px; color: #7a6f66; }
    .p-title { font-size: 64px; font-weight: 900; margin: 10px 0 18px; line-height: 1.3; }
    .p-body { font-size: 40px; line-height: 1.5; }
    .p-amount { font-size: 80px; font-weight: 900; color: #b3261e; margin-top: 16px; }
    .p-note { font-size: 28px; color: #8a7f76; margin-top: 12px; }
    .phone { background: #ffffff; border-radius: 40px; border: 14px solid #16181c; overflow: hidden; color: #1f2328; box-shadow: 0 18px 40px rgba(0,0,0,0.45); }
    .ph-bar { background: #f0f2f5; font-size: 34px; font-weight: 700; padding: 18px 28px; border-bottom: 2px solid #e2e5e9; }
    .ph-body { padding: 28px; display: flex; flex-direction: column; gap: 18px; }
    .bub { font-size: 44px; line-height: 1.4; padding: 18px 26px; border-radius: 28px; max-width: 86%; }
    .bub.them { background: #eef0f3; align-self: flex-start; }
    .bub.me { background: #3b82f6; color: #fff; align-self: flex-end; }
    .mail .m-from { font-size: 32px; color: #5b636b; } .mail .m-sub { font-size: 48px; font-weight: 900; } .mail .m-body { font-size: 34px; color: #3a4047; }
    .mail .m-st { font-size: 34px; font-weight: 700; color: #1f6f5c; }
    .call { text-align: center; padding: 40px 0 46px; background: #20262e; color: #fff; }
    .c-label { font-size: 36px; color: #b8c1cc; } .c-ava { width: 150px; height: 150px; border-radius: 50%; background: #8a96a6; margin: 26px auto; }
    .c-name { font-size: 64px; font-weight: 900; }
    .c-btns { display: flex; justify-content: center; gap: 160px; margin-top: 40px; } .c-btns span { width: 120px; height: 120px; border-radius: 50%; display: inline-block; }
    .c-btns .no { background: #e5484d; } .c-btns .yes { background: #30a46c; }
    .app { background: #ffffff; border-radius: 22px; overflow: hidden; box-shadow: 0 18px 40px rgba(0,0,0,0.45); text-align: center; color: #1f2328; }
    .app-bar { background: #1f6f5c; color: #fff; font-size: 34px; font-weight: 700; padding: 18px; }
    .app-label { font-size: 34px; color: #5b636b; margin-top: 30px; } .app-amt { font-size: 104px; font-weight: 900; } .app-gap { font-size: 36px; padding: 18px 0 34px; } .app-gap b { color: #b3261e; }
    .endcard { position: absolute; left: 110px; top: 480px; width: 860px; background: #fffaf0; color: #2a2010; border-radius: 22px; padding: 46px 40px; text-align: center; box-shadow: 0 18px 40px rgba(0,0,0,0.4); }
    .e-l { font-size: 70px; font-weight: 900; line-height: 1.35; }
    .e-brand { margin-top: 26px; font-size: 56px; font-weight: 900; color: #1f6f5c; }
    .e-cta { margin-top: 14px; font-size: 34px; color: #5b5346; }
  </style>
  <div id="root" data-composition-id="hud" data-width="${W}" data-height="${H}">
    <div id="hud-vig"></div>
${NOTE ? `    <div id="note">${NOTE}</div>` : ""}
${els.join("\n")}
  </div>
  <script>
    (() => {
      const tl = gsap.timeline({ paused: true });
${anims.map((a) => "      " + a).join("\n")}
      window.__timelines["hud"] = tl;
    })();
  </script>
</template>
`;

// ---------- 5. sound and the page ----------
const VARS = [
  { id: "artStyle", type: "enum", label: "絵柄", default: "toy", options: [{ value: "toy", label: "トイ風（丸み）" }, { value: "block", label: "角ばった3D" }] },
  { id: "outline", type: "boolean", label: "輪郭線", default: true },
  { id: "outlineWidth", type: "number", label: "輪郭線の太さ", default: 1, min: 0, max: 2, step: 0.1, unit: "倍" },
  { id: "vignette", type: "number", label: "画面ふちの暗さ", default: 0.35, min: 0, max: 1, step: 0.05 },
  { id: "phoneGlow", type: "number", label: "スマホ画面の明るさ", default: 0.4, min: 0, max: 1, step: 0.05 },
  { id: "quality", type: "enum", label: "3Dの画質", default: "high", options: [{ value: "high", label: "高画質（2倍で描く）" }, { value: "standard", label: "標準（書き出しが速い）" }] },
  { id: "hoodieColor", type: "color", label: "服の色", default: LOOK_DEFAULTS.hoodieColor },
  { id: "faceShape", type: "enum", label: "顔の形", default: LOOK_DEFAULTS.faceShape, options: [{ value: "square", label: "四角（角丸）" }, { value: "round", label: "丸" }] },
  { id: "hoodieStrings", type: "boolean", label: "パーカーのひも", default: true },
  { id: "pantsColor", type: "color", label: "ズボンの色", default: LOOK_DEFAULTS.pantsColor },
  { id: "hairColor", type: "color", label: "髪の色", default: LOOK_DEFAULTS.hairColor },
  { id: "skinColor", type: "color", label: "肌の色", default: "#f1c7a1" },
  { id: "walkSpeed", type: "number", label: "歩く速さ", default: 1, min: 0.6, max: 1.4, step: 0.05, unit: "倍" },
  { id: "cameraDistance", type: "number", label: "カメラの距離", default: 1, min: 0.8, max: 1.4, step: 0.05, unit: "倍" },
  { id: "brightness", type: "number", label: "明るさ", default: 1, min: 0.7, max: 1.4, step: 0.05, unit: "倍" },
  { id: "captionSize", type: "number", label: "字幕の大きさ", default: 112, min: 84, max: 130, step: 2, unit: "px" },
];
const seed = Object.fromEntries(VARS.map((v) => [v.id, v.default]));
const host = (id, src, start, d, track, kind, z) => `      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${src}"
        data-start="${start}" data-duration="${d}" data-track-index="${track}" data-track-kind="${kind}"
        data-width="${W}" data-height="${H}" style="z-index:${z}"></div>`;
const index = `<!doctype html>
<html lang="ja" data-composition-variables='${JSON.stringify(VARS)}'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.149.0/build/three.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: #101a33; }
      #root { width: 100%; height: 100%; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="${W}" data-height="${H}">
${host("world", "world.html", 0, DUR, 1, "graphics", 1)}
${host("hud", "hud.html", 0, DUR, 2, "graphics", 2)}
${host("captions", "captions.html", 0, DUR, 3, "captions", 3)}
${S.map((s) => `      <audio id="vo-${s.i}" src="${s.wav}" data-start="${s.at}" data-duration="${s.voiceDur.toFixed(2)}" data-track-index="4" data-volume="1"></audio>`).join("\n")}
${sfx.map((x, k) => `      <audio id="${x.id}" src="assets/sfx/${x.src}" data-start="${x.at.toFixed(2)}" data-duration="${SFX_LEN[x.src]}" data-track-index="${5 + (k % 2)}" data-volume="${x.vol}"></audio>`).join("\n")}
    </div>
    <script>
      const vars = Object.assign(${JSON.stringify(seed)}, (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {});
      window.__REEL_VARS = vars;
      const rs = document.documentElement.style;
      if (vars.captionSize) rs.setProperty("--cap-size", vars.captionSize + "px");
      if (vars.vignette !== undefined) rs.setProperty("--vig", vars.vignette);
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`;
writeFileSync("compositions/hud.html", hud);
writeFileSync("compositions/captions.html", captions);
writeFileSync("index.html", index);
console.log("built: story", S.length, "sentences", caps.length, "captions", schedule.length, "shots", "dur", DUR + "s");
