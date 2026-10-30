// Builds index.html, compositions/hud.html and compositions/captions.html from the STORY below.
// compositions/world.html (the 3D) is hand-written and keyed to the same chapter times.
// For a new episode, edit STORY (and the shots in world.html) and run `node build.mjs`.
import { writeFileSync } from "node:fs";

const W = 1080, H = 1920, DUR = 42;

const STORY = {
  title: ["もしもAIを使わず", "5年たったら"],
  sub: "営業ひとすじ会社員の、その後",
  countdown: 3.2,
  chapters: [
    { at: 3.2, name: "今日" },
    { at: 9.5, name: "1年後" },
    { at: 16.5, name: "3年後" },
    { at: 23, name: "その夜" },
    { at: 29, name: "5年後" },
    { at: 35.5, name: "もしも" },
  ],
  captions: [
    [3.4, "AIは、まだいいや"],
    [6.0, "今のやり方で回ってるし"],
    [9.7, "帰り道、会社から通知"],
    [13.6, "「各自で習得」…？"],
    [16.7, "異動の打診が来た"],
    [19.8, "<b>断る理由</b>がなかった"],
    [23.2, "転職サイトを開いた"],
    [26.2, "条件は<b>「AI経験」</b>"],
    [29.2, "同じ道を、毎日歩く"],
    [32.3, "選べる道は<b>1つ</b>だけ"],
    [35.7, "もしも、あの日から"],
    [37.9, "夜30分、<b>AI</b>に使ったら？"],
  ],
  // mood: a dark red wash over the bad stretch
  mood: [16.5, 29],
};

// ---------- cards (each a timed clip) ----------
const CARDS = [
  {
    id: "card-post", at: 4.0, until: 9.2, sfx: "key-press",
    html: `<div class="post">
      <div class="post-row" id="post-1"><div class="ava"></div><div><div class="who">同期・田中 <span>21:48</span></div>
        <div class="txt">提案書、最近ぜんぶ<br>AIで下書きしてる</div></div></div>
      <div class="post-row" id="post-2"><div class="ava"></div><div><div class="who">同期・田中 <span>21:49</span></div>
        <div class="txt">一緒にやってみない？</div></div></div>
    </div>`,
  },
  {
    id: "card-letter", at: 13.5, until: 16.4, sfx: "whoosh-short",
    html: `<div class="paper">
      <div class="p-small">社内のお知らせ</div>
      <div class="p-title">営業資料の作成を<br>AIツールに統一します</div>
      <div class="p-body">使い方は<br>各自で習得してください</div>
    </div>`,
  },
  {
    id: "card-bill", at: 17.2, until: 22.8, sfx: "impact-bass-1",
    html: `<div class="paper">
      <div class="p-small">人事部より</div>
      <div class="p-title">配置転換のご相談</div>
      <div class="p-body">営業部の体制見直しに伴い</div>
      <div class="p-amount">異動先 未定</div>
      <div class="p-note">※架空の例です</div>
    </div>`,
  },
  {
    id: "card-bank", at: 23.6, until: 28.8, sfx: "pop",
    html: `<div class="app">
      <div class="app-bar">転職サイト</div>
      <div class="app-label">あなたの経歴で応募できる求人</div>
      <div class="app-amt">3件</div>
      <div class="app-gap">多くの求人の条件 <b>AIの実務経験</b></div>
    </div>`,
  },
  {
    id: "card-deal", at: 29.6, until: 35.2, sfx: "pop",
    html: `<div class="paper">
      <div class="p-title" style="font-size:52px">5年間で増えたもの</div>
      <table class="deal">
        <tr><td>使えるAI</td><td>0個</td></tr>
        <tr><td>語れる実績</td><td>0件</td></tr>
        <tr><td>選べる道</td><td>1つ <em>5年前は3つ</em></td></tr>
      </table>
      <div class="p-note">※架空の例です</div>
    </div>`,
  },
  {
    id: "card-end", at: 38.1, until: 41.95, sfx: "pop",
    html: `<div class="endcard">続きは次の動画で。<br>見たい人はコメントへ</div>`,
  },
];

// ---------- hud ----------
const chapterEls = STORY.chapters.map((c, i) => {
  const until = i + 1 < STORY.chapters.length ? STORY.chapters[i + 1].at : DUR;
  return `      <div id="chap-${i}" class="chap-name clip" data-start="${c.at}" data-duration="${(until - c.at).toFixed(2)}"><span>${c.name}</span></div>`;
}).join("\n");
const cardEls = CARDS.map((c) =>
  `      <div id="${c.id}" class="card clip" data-start="${c.at}" data-duration="${(c.until - c.at).toFixed(2)}"><div class="card-in">${c.html}</div></div>`
).join("\n");

const hud = `<template>
  <style>
    #root { position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; }
    #hud-vig { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.6) 100%); opacity: var(--vig, 0.35); }
    #hud-mood { position: absolute; inset: 0; opacity: 0; }
    #hud-mood-in { position: absolute; inset: 0; background: #4a0b18; mix-blend-mode: multiply; opacity: var(--mood, 0.55); }
    #hud-title { position: absolute; left: 0; top: 330px; width: 1080px; text-align: center; color: #fff; }
    #hud-title .t1, #hud-title .t2 { font-weight: 900; font-size: 92px; line-height: 1.18; -webkit-text-stroke: 14px rgba(20,16,12,0.9); paint-order: stroke fill; }
    #hud-title .t2 { color: #9fd3ff; }
    #hud-title .sub { margin-top: 18px; font-size: 44px; font-weight: 700; -webkit-text-stroke: 9px rgba(20,16,12,0.85); paint-order: stroke fill; }
    #hud-cd { position: absolute; left: 90px; top: 700px; color: #fff; text-shadow: 0 4px 14px rgba(0,0,0,0.6); }
    #hud-cd .l { font-size: 40px; font-weight: 700; -webkit-text-stroke: 8px rgba(20,16,12,0.85); paint-order: stroke fill; }
    #hud-cd .n { font-family: "JetBrains Mono", monospace; font-size: 110px; font-weight: 700; line-height: 1; -webkit-text-stroke: 12px rgba(20,16,12,0.9); paint-order: stroke fill; }
    #hud-chap { position: absolute; left: 80px; top: 860px; width: 420px; height: 60px; color: #fff; }
    #hud-chap .since { font-size: 40px; font-weight: 700; -webkit-text-stroke: 8px rgba(20,16,12,0.85); paint-order: stroke fill; }
    #root .chap-name { position: absolute; left: 80px; top: 912px; width: 560px; height: 130px; }
    .chap-name span { display: inline-block; font-size: 112px; font-weight: 900; color: var(--accent, #ffd36a); line-height: 1.1;
      -webkit-text-stroke: 12px rgba(20,16,12,0.85); paint-order: stroke fill; white-space: nowrap; }
    #hud-bar { position: absolute; left: 80px; top: 1052px; width: 300px; height: 10px; border-radius: 5px; background: rgba(255,255,255,0.35); }
    #hud-bar-fill { position: absolute; left: 0; top: 0; height: 10px; width: 300px; border-radius: 5px; background: #9fd3ff; transform-origin: 0 50%; }
    #hud-stats { position: absolute; right: 70px; top: 790px; width: 400px; text-align: right; color: #fff; }
    #hud-note { position: absolute; left: 60px; top: 284px; font-size: 28px; font-weight: 700; color: #ffffff; background: rgba(15,12,10,0.62); padding: 4px 14px; border-radius: 8px; }
    .st { margin-bottom: 10px; }
    .st .k { font-size: 30px; font-weight: 700; color: #fff; -webkit-text-stroke: 8px rgba(20,16,12,0.85); paint-order: stroke fill; }
    .st .v { font-size: 56px; font-weight: 900; line-height: 1.05; -webkit-text-stroke: 10px rgba(20,16,12,0.85); paint-order: stroke fill; }
    #st-bill .v { color: #ff7b5c; } #st-save .v { color: #ffd36a; } #st-rest .v { color: #ff9f7a; }
    .card { position: absolute; left: 0; top: 340px; width: 1080px; display: flex; justify-content: center; }
    .card-in { width: 860px; }
    .paper { background: #f7f4ee; border-radius: 14px; padding: 30px 44px; color: #2a2522; box-shadow: 0 18px 40px rgba(0,0,0,0.45); text-align: center; }
    .p-small { font-size: 32px; color: #7a6f66; }
    .p-title { font-size: 56px; font-weight: 900; margin: 10px 0 18px; line-height: 1.3; }
    .p-body { font-size: 36px; line-height: 1.5; }
    .p-amount { font-size: 80px; font-weight: 900; color: #b3261e; margin-top: 16px; }
    .p-note { font-size: 28px; color: #8a7f76; margin-top: 12px; }
    .deal { width: 100%; border-collapse: collapse; font-size: 38px; margin-top: 0; }
    .deal td { padding: 10px 6px; border-top: 2px solid #e2dbd0; text-align: left; }
    .deal td:last-child { text-align: right; font-weight: 900; }
    .deal em { font-style: normal; font-size: 28px; font-weight: 500; color: #3b7a4c; margin-left: 8px; }
    .post { background: #ffffff; border-radius: 18px; padding: 18px 30px; box-shadow: 0 18px 40px rgba(0,0,0,0.45); }
    .post-row { display: flex; gap: 22px; padding: 22px 0; border-bottom: 2px solid #eceff2; text-align: left; }
    .post-row:last-child { border-bottom: 0; }
    .ava { flex: 0 0 76px; height: 76px; border-radius: 50%; background: #c3cad3; }
    .who { font-size: 32px; font-weight: 700; color: #1f2328; } .who span { font-weight: 400; color: #8a9199; }
    .txt { font-size: 40px; line-height: 1.45; color: #1f2328; margin-top: 4px; }
    .app { background: #ffffff; border-radius: 22px; overflow: hidden; box-shadow: 0 18px 40px rgba(0,0,0,0.45); text-align: center; color: #1f2328; }
    .app-bar { background: #1f6f5c; color: #fff; font-size: 34px; font-weight: 700; padding: 18px; }
    .app-label { font-size: 34px; color: #5b636b; margin-top: 30px; }
    .app-amt { font-size: 104px; font-weight: 900; }
    .app-gap { font-size: 36px; padding: 18px 0 34px; } .app-gap b { color: #b3261e; }
    .endcard { background: #ffd36a; color: #2a2010; border-radius: 18px; padding: 40px; font-size: 64px; font-weight: 900; line-height: 1.35; text-align: center; box-shadow: 0 18px 40px rgba(0,0,0,0.4); }
  </style>
  <div id="root" data-composition-id="hud" data-width="${W}" data-height="${H}">
    <div id="hud-vig"></div>
    <div id="hud-mood"><div id="hud-mood-in"></div></div>
    <div id="hud-title" class="clip" data-start="0" data-duration="${STORY.countdown}">
      <div class="t1">${STORY.title[0]}</div><div class="t2">${STORY.title[1]}</div><div class="sub">${STORY.sub}</div>
    </div>
    <div id="hud-cd" class="clip" data-start="0" data-duration="${STORY.countdown}"><div class="l">始まりまで</div><div class="n" id="hud-cd-n">0:03.200</div></div>
    <div id="hud-chap" class="clip" data-start="${STORY.chapters[0].at}" data-duration="${(DUR - STORY.chapters[0].at).toFixed(2)}">
      <div class="since">あの日から</div>
    </div>
${chapterEls}
    <div id="hud-bar" class="clip" data-start="${STORY.chapters[0].at}" data-duration="${(DUR - STORY.chapters[0].at).toFixed(2)}"><div id="hud-bar-fill"></div></div>
    <div id="hud-stats" class="clip" data-start="3.4" data-duration="${(DUR - 3.4).toFixed(2)}">
      <div class="st" id="st-save"><div class="k">使えるAI</div><div class="v" id="st-save-v">0個</div></div>
      <div class="st" id="st-bill"><div class="k" id="st-bill-k">選べる道</div><div class="v" id="st-bill-v">3つ</div></div>
      <div class="st" id="st-rest"><div class="k">語れる実績</div><div class="v">0件</div></div>
    </div>
    <div id="hud-note">※この動画はフィクションです</div>
${cardEls}
  </div>
  <script>
    (() => {
      const tl = gsap.timeline({ paused: true });
      const cdEl = document.querySelector("#hud-cd-n");
      const cd = { v: ${STORY.countdown} };
      tl.fromTo(cd, { v: ${STORY.countdown} }, { v: 0, duration: ${STORY.countdown}, ease: "none",
        onUpdate: () => (cdEl.textContent = "0:0" + Math.max(0, cd.v).toFixed(3)) }, 0);
      tl.fromTo("#hud-title .t1, #hud-title .t2", { scale: 1.08 }, { scale: 1, duration: ${STORY.countdown}, ease: "none" }, 0);
      // chapter names slide in from the left, the bar fills across the story
${STORY.chapters.map((c, i) => `      tl.fromTo("#chap-${i} span", { x: -80, opacity: 0 }, { x: 0, opacity: 1, duration: 0.4, ease: "power3.out" }, ${c.at});`).join("\n")}
      tl.fromTo("#hud-chap .since", { opacity: 0 }, { opacity: 1, duration: 0.3 }, ${STORY.chapters[0].at});
      tl.fromTo("#hud-bar-fill", { scaleX: 0 }, { scaleX: 1, duration: ${(DUR - STORY.chapters[0].at).toFixed(2)}, ease: "none" }, ${STORY.chapters[0].at});
      // mood
      tl.fromTo("#hud-mood", { opacity: 0 }, { opacity: 1, duration: 0.8, ease: "power1.inOut" }, ${STORY.mood[0]});
      tl.to("#hud-mood", { opacity: 0, duration: 0.8, ease: "power1.inOut" }, ${STORY.mood[1]});
      // stats: the bill appears, then becomes the settlement; savings drain; the remainder appears
      const num = (sel, from, to, at, d, unit = "万円") => {
        const o = { v: from }, el = document.querySelector(sel);
        tl.fromTo(o, { v: from }, { v: to, duration: d, ease: "power2.out", onUpdate: () => (el.textContent = Math.round(o.v) + unit) }, at);
      };
      // stats: AI skills stay at 0 while the choices shrink 3 -> 2 -> 1; the track record (0) shows up at year 5
      tl.fromTo("#st-save", { x: 120, opacity: 0 }, { x: 0, opacity: 1, duration: 0.4, ease: "power3.out" }, 3.4);
      tl.fromTo("#st-bill", { x: 120, opacity: 0 }, { x: 0, opacity: 1, duration: 0.4, ease: "power3.out" }, 3.6);
      const pulse = (sel, at) => tl.fromTo(sel, { scale: 1 }, { scale: 1.12, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: "100% 50%" }, at);
      num("#st-bill-v", 3, 2, 13.8, 0.6, "つ"); pulse("#st-bill .v", 13.8);
      num("#st-bill-v", 2, 1, 19.9, 0.6, "つ"); pulse("#st-bill .v", 19.9);
      tl.fromTo("#st-rest", { x: 120, opacity: 0 }, { x: 0, opacity: 1, duration: 0.4, ease: "power3.out" }, 32.4);
      tl.fromTo("#hud-stats", { opacity: 1 }, { opacity: 0, duration: 0.5 }, 35.5);
      // cards drop in and settle
${CARDS.map((c) => `      tl.fromTo("#${c.id} .card-in", { y: -140, opacity: 0, rotation: -2 }, { y: 0, opacity: 1, rotation: 0, duration: 0.5, ease: "back.out(1.6)" }, ${c.at});`).join("\n")}
      tl.fromTo("#post-2", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 6.2);
      window.__timelines["hud"] = tl;
    })();
  </script>
</template>
`;

// ---------- captions ----------
const caps = STORY.captions.map(([at, html], i) => {
  const until = i + 1 < STORY.captions.length ? STORY.captions[i + 1][0] : DUR - 0.05;
  return { id: `cap-${i}`, at, d: +(until - at).toFixed(2), html };
});
const captions = `<template>
  <style>
    #root { position: absolute; inset: 0; }
    .cap { position: absolute; left: 0; top: 1150px; width: 1080px; text-align: center; }
    .cap span { display: inline-block; font-family: "Noto Sans JP", sans-serif; font-weight: 900; font-size: var(--cap-size, 84px); line-height: 1.2;
      color: #ffffff; -webkit-text-stroke: 16px #15110e; paint-order: stroke fill; white-space: nowrap; }
    .cap b { color: #ff7b5c; }
  </style>
  <div id="root" data-composition-id="captions" data-width="${W}" data-height="${H}">
${caps.map((c) => `    <div id="${c.id}" class="cap clip" data-start="${c.at}" data-duration="${c.d}"><span>${c.html}</span></div>`).join("\n")}
  </div>
  <script>
    (() => {
      const tl = gsap.timeline({ paused: true });
${caps.map((c) => `      tl.fromTo("#${c.id} span", { scale: 0.8, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.22, ease: "back.out(2.6)" }, ${c.at});`).join("\n")}
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
`;

// ---------- sound ----------
const SFX_LEN = { "whoosh.mp3": 0.57, "whoosh-short.mp3": 0.57, "pop.mp3": 0.72, "impact-bass-1.mp3": 2.1, "key-press.mp3": 0.3 };
const sfx = [];
sfx.push({ id: "sfx-start", src: "whoosh.mp3", at: STORY.countdown - 0.12, vol: 0.45, track: 3 });
STORY.chapters.slice(1).forEach((c, i) => sfx.push({ id: `sfx-chap-${i}`, src: i % 2 ? "whoosh.mp3" : "whoosh-short.mp3", at: c.at - 0.12, vol: 0.35, track: 3 }));
CARDS.forEach((c) => sfx.push({ id: `sfx-${c.id}`, src: `${c.sfx}.mp3`, at: c.at + 0.05, vol: c.sfx === "impact-bass-1" ? 0.6 : 0.45, track: 4 }));
sfx.push({ id: "sfx-post2", src: "key-press.mp3", at: 6.25, vol: 0.45, track: 4 });
sfx.push({ id: "sfx-zero", src: "pop.mp3", at: 32.25, vol: 0.4, track: 4 });

const host = (id, src, start, dur, track, kind, z) => `      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${src}"
        data-start="${start}" data-duration="${dur}" data-track-index="${track}" data-track-kind="${kind}"
        data-width="${W}" data-height="${H}" style="z-index:${z}"></div>`;

const index = `<!doctype html>
<html lang="ja" data-composition-variables='[{"id": "artStyle", "type": "enum", "label": "絵柄", "default": "toy", "options": [{"value": "toy", "label": "トイ風（丸み）"}, {"value": "block", "label": "角ばった3D"}]}, {"id": "outline", "type": "boolean", "label": "輪郭線", "default": true}, {"id": "outlineWidth", "type": "number", "label": "輪郭線の太さ", "default": 1, "min": 0, "max": 2, "step": 0.1, "unit": "倍"}, {"id": "vignette", "type": "number", "label": "画面ふちの暗さ", "default": 0.35, "min": 0, "max": 1, "step": 0.05}, {"id": "phoneGlow", "type": "number", "label": "スマホ画面の明るさ", "default": 0.4, "min": 0, "max": 1, "step": 0.05}, {"id": "quality", "type": "enum", "label": "3Dの画質", "default": "high", "options": [{"value": "high", "label": "高画質（2倍で描く）"}, {"value": "standard", "label": "標準（書き出しが速い）"}]}, {"id": "hoodieColor", "type": "color", "label": "服の色", "default": "#39507a"}, {"id": "faceShape", "type": "enum", "label": "顔の形", "default": "square", "options": [{"value": "square", "label": "四角（角丸）"}, {"value": "round", "label": "丸"}]}, {"id": "hoodieStrings", "type": "boolean", "label": "パーカーのひも", "default": true}, {"id": "pantsColor", "type": "color", "label": "ズボンの色", "default": "#5a5f68"}, {"id": "hairColor", "type": "color", "label": "髪の色", "default": "#3a2a20"}, {"id": "skinColor", "type": "color", "label": "肌の色", "default": "#f1c7a1"}, {"id": "walkSpeed", "type": "number", "label": "歩く速さ", "default": 1, "min": 0.6, "max": 1.4, "step": 0.05, "unit": "倍"}, {"id": "cameraDistance", "type": "number", "label": "カメラの距離", "default": 1, "min": 0.8, "max": 1.4, "step": 0.05, "unit": "倍"}, {"id": "brightness", "type": "number", "label": "明るさ", "default": 1, "min": 0.7, "max": 1.4, "step": 0.05, "unit": "倍"}, {"id": "moodStrength", "type": "number", "label": "つらい場面の赤み", "default": 0.55, "min": 0, "max": 1, "step": 0.05}, {"id": "accentColor", "type": "color", "label": "章ラベルの色", "default": "#ffd36a"}, {"id": "captionSize", "type": "number", "label": "字幕の大きさ", "default": 84, "min": 64, "max": 100, "step": 2, "unit": "px"}]'>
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
${host("captions", "captions.html", 0, DUR, 5, "captions", 3)}
${sfx.map((x) => `      <audio id="${x.id}" src="assets/sfx/${x.src}" data-start="${x.at.toFixed(2)}" data-duration="${SFX_LEN[x.src]}" data-track-index="${x.track + 3}" data-volume="${x.vol}"></audio>`).join("\n")}
    </div>
    <script>
      // The video's adjustable values: the 3D reads window.__REEL_VARS, the text reads CSS variables.
      const vars = (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {};
      window.__REEL_VARS = vars;
      const rs = document.documentElement.style;
      if (vars.accentColor) rs.setProperty("--accent", vars.accentColor);
      if (vars.captionSize) rs.setProperty("--cap-size", vars.captionSize + "px");
      if (vars.moodStrength !== undefined) rs.setProperty("--mood", vars.moodStrength);
      if (vars.vignette !== undefined) rs.setProperty("--vig", vars.vignette);
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`;

writeFileSync("compositions/hud.html", hud);
writeFileSync("compositions/captions.html", captions);
writeFileSync("index.html", index);
console.log("built: chapters", STORY.chapters.length, "cards", CARDS.length, "captions", caps.length, "sfx", sfx.length);

