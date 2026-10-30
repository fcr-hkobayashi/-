// 型④「作品の連打」: a fixed headline on top, the things you made shown one after another, then "あなたも".
// WORKS can be your own files (images or screen recordings in assets/works/) or the built-in sample tiles (html: "name").
// With BGM set, the cuts land on the music's beats (the build runs `hyperframes beats` for you).
// Edit the block below, then run `node build.mjs`.
import { writeFileSync, existsSync, readFileSync, statSync } from "node:fs";
import { execFileSync } from "node:child_process";

const W = 1080, H = 1920;

// ================= edit here =================
const HEADLINE = ["営業しかしてなかった私が", "AIで作ったもの", "全部見せます"];
const NOTE = "※見本のイメージです";          // small note under the headline ("" to hide). Use real work and say so when you post.
const WORK_SEC = 1.3;                        // how long each work stays (without BGM; with BGM it snaps to the nearest beats)
const BGM = null;                            // e.g. "assets/bgm.mp3" (you need the rights to the music)
// Each work: { src: "assets/works/01.png" } or a video { src: "assets/works/02.mp4", from: 3.0 } (from = start second in the file)
// or a sample tile { html: "slides" | "banner" | "minutes" | "mail" | "sheet" | "lp" | "thumb" | "flow" | "logo" | "delivered" }
const WORKS = [
  { html: "slides" }, { html: "banner" }, { html: "minutes" }, { html: "mail" }, { html: "sheet" },
  { html: "lp" }, { html: "thumb" }, { html: "flow" }, { html: "logo" }, { html: "delivered" },
];
const OUTRO = { text: "あなたも", sec: 2.4 };   // the last card
// =============================================

for (const w of WORKS) if (w.src && !existsSync(w.src)) throw new Error(`work not found: ${w.src}`);

// ---------- timing: fixed, or on the beats ----------
const head = 0.25;
let cuts = [];
if (BGM) {
  if (!existsSync(BGM)) throw new Error(`BGM not found: ${BGM}`);
  const beatsFile = `beats/${BGM}.json`;
  if (!existsSync(beatsFile) || statSync(beatsFile).mtimeMs < statSync(BGM).mtimeMs) {
    // the beat tool reads the music from index.html, so write a bare page first
    writeFileSync("index.html", `<!doctype html><html><head><meta charset="UTF-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="60" data-width="${W}" data-height="${H}"><audio id="bgm" src="${BGM}" data-start="0" data-duration="60" data-track-index="1" data-timeline-role="music"></audio></div>
<script>window.__timelines["main"]=gsap.timeline({paused:true});</script></body></html>\n`);
    execFileSync("npx", ["--yes", "hyperframes@0.8.191", "beats", "--json"], { stdio: "inherit" });
  }
  const beats = JSON.parse(readFileSync(beatsFile, "utf8")).beats.map((b) => b.time);
  const step = beats.length > 1 ? (beats[beats.length - 1] - beats[0]) / (beats.length - 1) : 0.5;
  const every = Math.max(1, Math.round(WORK_SEC / step));
  const startBeat = beats.findIndex((t) => t >= head);
  for (let k = 0; k <= WORKS.length; k++) {
    const b = beats[startBeat + k * every];
    cuts.push(b !== undefined ? b : cuts[cuts.length - 1] + every * step);
  }
} else {
  for (let k = 0; k <= WORKS.length; k++) cuts.push(head + k * WORK_SEC);
}
cuts = cuts.map((t) => +t.toFixed(3));
const OUT_AT = cuts[WORKS.length];
const DUR = +(OUT_AT + OUTRO.sec).toFixed(2);

// ---------- the built-in sample tiles (stand-ins until you have your own work) ----------
const TILES = {
  slides: `<div class="t slides"><div class="s-top">ご提案資料</div><div class="s-h">営業効率を<br>30%上げる3つの施策</div><div class="bars"><i style="height:38%"></i><i style="height:56%"></i><i style="height:84%"></i></div></div>`,
  banner: `<div class="t banner"><div class="b-tag">NEW</div><div class="b-h">はじめての<br>AI活用セミナー</div><div class="b-btn">無料で申し込む</div></div>`,
  minutes: `<div class="t doc"><div class="d-h">会議の議事録（AIで自動要約）</div><ul><li>来月の目標：新規10件</li><li>担当：田中・佐藤</li><li>次回：金曜 15:00</li></ul><div class="d-tag">要約にかかった時間 30秒</div></div>`,
  mail: `<div class="t doc"><div class="d-h">営業メールの下書き</div><p>〇〇様<br>先日はお時間をいただき<br>ありがとうございました。<br>ご相談の件、3つの案を<br>お送りします…</p></div>`,
  sheet: `<div class="t sheet"><div class="d-h">顧客リスト（AIで整理）</div><table><tr><th>会社</th><th>状況</th><th>次の一手</th></tr><tr><td>A社</td><td>提案中</td><td>見積送付</td></tr><tr><td>B社</td><td>検討中</td><td>事例共有</td></tr><tr><td>C社</td><td>受注</td><td>お礼</td></tr></table></div>`,
  lp: `<div class="t lp"><div class="l-nav">LOGO　　サービス　料金　お問い合わせ</div><div class="l-h">働き方に、<br>もう一つの選択肢を。</div><div class="l-btn">無料で相談する</div></div>`,
  thumb: `<div class="t thumb"><div class="th-h">【5分でわかる】</div><div class="th-b">AIで<br>資料づくり</div><div class="th-play"></div></div>`,
  flow: `<div class="t flow"><div class="d-h">日報の自動化</div><div class="f-row"><span>フォーム</span><b>→</b><span>AIで要約</span><b>→</b><span>チャットに通知</span></div></div>`,
  logo: `<div class="t logo"><div class="lg-mark"></div><div class="lg-name">mirai lab</div><div class="lg-sub">AIで作ったロゴ案</div></div>`,
  delivered: `<div class="t delivered"><div class="dv-check">✓</div><div class="dv-h">はじめての納品</div><div class="dv-s">提案資料のデザイン（10ページ）</div></div>`,
};

// ---------- the page ----------
const works = WORKS.map((w, k) => {
  const at = cuts[k], d = +(cuts[k + 1] - cuts[k]).toFixed(3);
  let inner;
  if (w.html) inner = TILES[w.html] || `<div class="t doc"><div class="d-h">${w.html}</div></div>`;
  else if (/\.(mp4|mov|webm)$/i.test(w.src)) inner = null;
  else inner = `<img src="${w.src}" alt="">`;
  return { k, at, d, w, inner };
});
const VARS = [
  { id: "headColor", type: "color", label: "見出しの色", default: "#ffffff" },
  { id: "bgColor", type: "color", label: "背景の色", default: "#000000" },
  { id: "headSize", type: "number", label: "見出しの大きさ", default: 64, min: 48, max: 84, step: 2, unit: "px" },
  { id: "zoom", type: "number", label: "作品のゆっくりズーム", default: 0.04, min: 0, max: 0.12, step: 0.01 },
];
const seed = Object.fromEntries(VARS.map((v) => [v.id, v.default]));
const index = `<!doctype html>
<html lang="ja" data-composition-variables='${JSON.stringify(VARS)}'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: ${W}px; height: ${H}px; overflow: hidden; background: var(--bg, #000); }
      #root { width: 100%; height: 100%; font-family: "Noto Sans JP", sans-serif; background: var(--bg, #000); }
      #headline { position: absolute; left: 0; top: 270px; width: ${W}px; text-align: center; color: var(--head, #fff); font-weight: 900; font-size: var(--head-size, 64px); line-height: 1.32; z-index: 5; }
      #note { position: absolute; left: 0; top: 1520px; width: ${W}px; text-align: center; color: #9aa3ad; font-size: 30px; z-index: 5; }
      .work { position: absolute; left: 60px; top: 560px; width: 960px; height: 900px; display: flex; align-items: center; justify-content: center; overflow: hidden; }
      .work-in { width: 960px; height: 900px; display: flex; align-items: center; justify-content: center; }
      .work img, .work video { max-width: 960px; max-height: 900px; object-fit: contain; }
      .t { width: 900px; height: 840px; border-radius: 18px; overflow: hidden; display: flex; flex-direction: column; justify-content: center; padding: 60px; color: #1f2328; background: #fff; }
      .slides { background: #f4f6fb; } .s-top { font-size: 34px; color: #4062bb; font-weight: 700; } .s-h { font-size: 64px; font-weight: 900; line-height: 1.3; margin: 20px 0 40px; }
      .bars { display: flex; gap: 40px; align-items: flex-end; height: 300px; } .bars i { flex: 1; background: #4062bb; border-radius: 10px 10px 0 0; }
      .banner { background: #ffcf3d; text-align: center; align-items: center; } .b-tag { background: #e5484d; color: #fff; font-size: 40px; font-weight: 900; padding: 6px 26px; border-radius: 40px; }
      .b-h { font-size: 96px; font-weight: 900; line-height: 1.25; margin: 40px 0; } .b-btn { background: #1f2328; color: #fff; font-size: 44px; font-weight: 700; padding: 22px 60px; border-radius: 60px; }
      .doc { background: #fff; } .d-h { font-size: 48px; font-weight: 900; margin-bottom: 36px; } .doc ul { font-size: 44px; line-height: 1.8; padding-left: 50px; } .doc p { font-size: 46px; line-height: 1.6; }
      .d-tag { margin-top: 40px; font-size: 36px; color: #1f6f5c; font-weight: 700; }
      .sheet table { width: 100%; border-collapse: collapse; font-size: 42px; } .sheet th, .sheet td { border: 3px solid #d0d6dd; padding: 22px; text-align: left; } .sheet th { background: #eef6f1; }
      .lp { background: linear-gradient(160deg, #e8f1ff, #ffffff); } .l-nav { font-size: 30px; color: #5b636b; margin-bottom: 80px; } .l-h { font-size: 74px; font-weight: 900; line-height: 1.3; } .l-btn { margin-top: 60px; align-self: flex-start; background: #2f6fe0; color: #fff; font-size: 42px; font-weight: 700; padding: 24px 50px; border-radius: 16px; }
      .thumb { background: #e5484d; color: #fff; text-align: left; position: relative; } .th-h { font-size: 56px; font-weight: 900; color: #ffe066; } .th-b { font-size: 150px; font-weight: 900; line-height: 1.15; }
      .th-play { position: absolute; right: 70px; bottom: 70px; width: 0; height: 0; border-left: 120px solid #fff; border-top: 75px solid transparent; border-bottom: 75px solid transparent; }
      .flow .f-row { display: flex; align-items: center; justify-content: space-between; } .flow span { background: #eef2f7; border: 4px solid #1f2328; border-radius: 18px; font-size: 36px; font-weight: 700; padding: 40px 20px; white-space: nowrap; } .flow b { font-size: 60px; }
      .logo { background: #f7f3ec; align-items: center; text-align: center; } .lg-mark { width: 260px; height: 260px; border-radius: 50%; background: conic-gradient(#2f6fe0, #30a46c, #ffcf3d, #2f6fe0); }
      .lg-name { font-size: 110px; font-weight: 900; margin-top: 40px; letter-spacing: 4px; } .lg-sub { font-size: 36px; color: #7a6f66; margin-top: 20px; }
      .delivered { background: #eaf7ef; align-items: center; text-align: center; } .dv-check { width: 220px; height: 220px; border-radius: 50%; background: #30a46c; color: #fff; font-size: 150px; font-weight: 900; line-height: 220px; }
      .dv-h { font-size: 96px; font-weight: 900; margin-top: 46px; } .dv-s { font-size: 40px; color: #3b5d47; margin-top: 18px; }
      #outro { position: absolute; inset: 0; background: #dfeefe; background-image: linear-gradient(#c7dcf5 2px, transparent 2px), linear-gradient(90deg, #c7dcf5 2px, transparent 2px); background-size: 80px 80px; z-index: 6; display: flex; align-items: center; justify-content: center; }
      #outro span { font-size: 150px; font-weight: 900; color: #1f3f73; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="${W}" data-height="${H}">
      <div id="headline" class="clip" data-start="0" data-duration="${OUT_AT}">${HEADLINE.join("<br>")}</div>
${NOTE ? `      <div id="note" class="clip" data-start="0" data-duration="${OUT_AT}">${NOTE}</div>` : ""}
${works.map(({ k, at, d, w, inner }) => inner === null
  ? `      <video id="work-${k}" class="work" src="${w.src}" data-start="${at}" data-duration="${d}" data-media-start="${w.from || 0}" data-track-index="2" playsinline muted></video>`
  : `      <div id="work-${k}" class="work clip" data-start="${at}" data-duration="${d}"><div class="work-in" id="work-in-${k}" data-layout-ignore>${inner}</div></div>`).join("\n")}
      <div id="outro" class="clip" data-start="${OUT_AT}" data-duration="${OUTRO.sec}"><span id="outro-t">${OUTRO.text}</span></div>
${BGM ? `      <audio id="bgm" src="${BGM}" data-start="0" data-duration="${DUR}" data-track-index="4" data-timeline-role="music" data-volume="0.8"></audio>`
  : works.map(({ k, at }) => `      <audio id="tick-${k}" src="assets/sfx/key-press.mp3" data-start="${at.toFixed(2)}" data-duration="0.3" data-track-index="${4 + (k % 2)}" data-volume="0.35"></audio>`).join("\n")}
      <audio id="sfx-outro" src="assets/sfx/pop.mp3" data-start="${OUT_AT.toFixed(2)}" data-duration="0.72" data-track-index="6" data-volume="0.45"></audio>
    </div>
    <script>
      const vars = Object.assign(${JSON.stringify(seed)}, (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {});
      const rs = document.documentElement.style;
      rs.setProperty("--head", vars.headColor); rs.setProperty("--bg", vars.bgColor); rs.setProperty("--head-size", vars.headSize + "px");
      const tl = gsap.timeline({ paused: true });
${works.filter((x) => x.inner !== null).map(({ k, at, d }) => `      tl.fromTo("#work-in-${k}", { scale: 1 }, { scale: 1 + vars.zoom, duration: ${d}, ease: "none" }, ${at});`).join("\n")}
      tl.fromTo("#outro-t", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2.2)" }, ${OUT_AT});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
`;
writeFileSync("index.html", index);
console.log("built: showcase", WORKS.length, "works", BGM ? "on beats" : `every ${WORK_SEC}s`, "dur", DUR + "s");
