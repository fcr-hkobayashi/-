// 型⑤「持ち物が飛び出す」: someone walks at the camera and their things fly out of the hand, one by one.
// Two ways to make it:
//   - 3D (default): the kit's character walks toward the camera; ITEMS with `kind` are 3D objects.
//   - Your own footage: set FOOTAGE to a video in assets/ and give ITEMS a `src` (a transparent PNG in assets/items/).
//     Make the PNG with: npx hyperframes remove-background photo.jpg -o assets/items/name.png
// Edit the block below, then run `node build.mjs`.
import { writeFileSync, readFileSync, existsSync } from "node:fs";

const W = 1080, H = 1920;

// ================= edit here =================
const DUR = 15;
const FOOTAGE = null;            // e.g. "assets/walk.mp4" (vertical, the person walks toward the camera)
const LOOK = "dusk";             // 3D only: dusk / gray / night / eve
// Each thing: at = when it leaves the hand (seconds), size = how big it shows (1 = as built). 3D: kind = phone / laptop / notebook / mug / card, lines = text on its screen or label.
// Footage: src = "assets/items/xxx.png", from = [x, y] where the hand is in the frame (px, 1080x1920).
const ITEMS = [
  { at: 1.4, kind: "notebook", size: 1.0, color: "#f0b74a", lines: [{ t: "れんらくちょう", size: 56 }] },
  { at: 3.8, kind: "mug", size: 1.45, color: "#f4efe6" },
  { at: 6.2, kind: "laptop", size: 0.78, lines: [{ t: "ChatGPT", size: 70 }, { t: "提案資料の下書き", size: 40, color: "#5b636b" }] },
  { at: 8.6, kind: "phone", size: 1.25, lines: [{ t: "コーチ", size: 46, color: "#1f6f5c" }, { t: "今日の宿題", size: 40 }, { t: "おつかれさまです", size: 40 }, { t: "明日の1on1", size: 40 }, { t: "21:30〜", size: 40 }] },
];
// Text at the end (optional). Lines are shown one after another.
const END = { at: 11.2, lines: ["全部、", "寝かしつけ後に回してる"], sub: "副業ママの持ち物" };
// The character's look for this template (the edit panel can still change it)
const LOOK_DEFAULTS = { hoodieColor: "#c98579", pantsColor: "#4f5562", hairColor: "#4a3326", faceShape: "round" };
// =============================================

const SFX_LEN = { "whoosh.mp3": 0.57, "whoosh-short.mp3": 0.57, "pop.mp3": 0.72, "impact-bass-1.mp3": 2.1, "key-press.mp3": 0.3, "chime.mp3": 2.5 };
const FLY = 0.45, HOLD = 0.9, OUT = 0.3;
if (FOOTAGE && !existsSync(FOOTAGE)) throw new Error(`FOOTAGE not found: ${FOOTAGE}`);
for (const it of ITEMS) if (it.src && !existsSync(it.src)) throw new Error(`item image not found: ${it.src}`);

// ---------- the 3D world (only without footage) ----------
const items3d = FOOTAGE ? [] : ITEMS.filter((i) => i.kind);
if (!FOOTAGE) {
  const schedule = [{ at: 0, until: DUR, shot: "walk-toward", look: LOOK, x0: -8 }];
  const shared = ["../shared", "../../shared"].map((d) => d + "/world.src.html").find((f) => existsSync(f));
  if (!shared) throw new Error("reel-kit/shared/world.src.html not found (keep this project inside reel-kit/ or reel-kit/episodes/)");
  let world = readFileSync(shared, "utf8");
  world = world.replace("/*@DUR*/42", String(DUR)).replace("/*@SCHEDULE*/[]", JSON.stringify(schedule)).replace("/*@ITEMS*/[]", JSON.stringify(items3d));
  writeFileSync("compositions/world.html", world);
}

// ---------- 2D items + end text ----------
const items2d = ITEMS.filter((i) => i.src);
const overlay = `<template>
  <style>
    #root { position: absolute; inset: 0; font-family: "Noto Sans JP", sans-serif; }
    .it { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
    .it img { position: absolute; left: 140px; top: 560px; width: 800px; height: 800px; object-fit: contain; }
    #end { position: absolute; left: 0; top: 1030px; width: 1080px; text-align: center; color: #fff; }
    #end .l { font-weight: 900; font-size: 92px; line-height: 1.22; -webkit-text-stroke: 14px rgba(20,16,12,0.9); paint-order: stroke fill; white-space: nowrap; }
    #end .s { margin-top: 18px; font-size: 44px; font-weight: 700; color: var(--accent, #ffd36a); -webkit-text-stroke: 9px rgba(20,16,12,0.85); paint-order: stroke fill; }
  </style>
  <div id="root" data-composition-id="overlay" data-width="${W}" data-height="${H}">
${items2d.map((it, i) => `    <div id="it-${i}" class="it clip" data-start="${it.at}" data-duration="${(FLY + HOLD + OUT).toFixed(2)}"><img id="it-img-${i}" src="${it.src}" alt=""></div>`).join("\n")}
${END ? `    <div id="end" class="clip" data-start="${END.at}" data-duration="${(DUR - END.at).toFixed(2)}">${END.lines.map((l, i) => `<div class="l" id="end-l${i}">${l}</div>`).join("")}${END.sub ? `<div class="s" id="end-s">${END.sub}</div>` : ""}</div>` : ""}
  </div>
  <script>
    (() => {
      const tl = gsap.timeline({ paused: true });
${items2d.map((it, i) => {
  const [fx, fy] = it.from || [540, 1300];
  const dx = fx - 540, dy = fy - 960;
  return `      tl.fromTo("#it-img-${i}", { x: ${dx}, y: ${dy}, scale: 0.16, rotation: -24, filter: "blur(10px)" }, { x: 0, y: 0, scale: 1, rotation: 0, filter: "blur(0px)", duration: ${FLY}, ease: "power3.out" }, ${it.at});
      tl.to("#it-img-${i}", { y: -18, scale: 1.05, duration: ${HOLD}, ease: "sine.inOut" }, ${(it.at + FLY).toFixed(2)});
      tl.to("#it-img-${i}", { scale: 2.6, opacity: 0, filter: "blur(14px)", duration: ${OUT}, ease: "power2.in" }, ${(it.at + FLY + HOLD).toFixed(2)});`;
}).join("\n")}
${END ? END.lines.map((l, i) => `      tl.fromTo("#end-l${i}", { scale: 0.7, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: "back.out(2.4)" }, ${(END.at + i * 0.7).toFixed(2)});`).join("\n") : ""}
${END && END.sub ? `      tl.fromTo("#end-s", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3 }, ${(END.at + END.lines.length * 0.7).toFixed(2)});` : ""}
      window.__timelines["overlay"] = tl;
    })();
  </script>
</template>
`;

// ---------- sound: a whoosh as each thing leaves the hand, a pop when it lands ----------
const sfx = [];
ITEMS.forEach((it, i) => {
  sfx.push({ id: `sfx-out-${i}`, src: "whoosh-short.mp3", at: Math.max(0, it.at - 0.05), vol: 0.5 });
  sfx.push({ id: `sfx-land-${i}`, src: "pop.mp3", at: it.at + FLY - 0.05, vol: 0.35 });
});
if (END) sfx.push({ id: "sfx-end", src: "chime.mp3", at: END.at, vol: 0.35 });

const VARS = [
  { id: "artStyle", type: "enum", label: "絵柄", default: "toy", options: [{ value: "toy", label: "トイ風（丸み）" }, { value: "block", label: "角ばった3D" }] },
  { id: "outline", type: "boolean", label: "輪郭線", default: true },
  { id: "outlineWidth", type: "number", label: "輪郭線の太さ", default: 1, min: 0, max: 2, step: 0.1, unit: "倍" },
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
  { id: "phoneGlow", type: "number", label: "スマホ画面の明るさ", default: 0.4, min: 0, max: 1, step: 0.05 },
  { id: "accentColor", type: "color", label: "小見出しの色", default: "#ffd36a" },
];
// the 3D reads the character's colors from __REEL_VARS; seed this template's own defaults
const seed = Object.fromEntries(VARS.map((v) => [v.id, v.default]));

const host = (id, src, start, dur, track, kind, z) => `      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${src}"
        data-start="${start}" data-duration="${dur}" data-track-index="${track}" data-track-kind="${kind}"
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
      #footage { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; object-fit: cover; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${DUR}" data-width="${W}" data-height="${H}">
${FOOTAGE
  ? `      <video id="footage" src="${FOOTAGE}" data-start="0" data-duration="${DUR}" data-track-index="1" playsinline muted style="z-index:1"></video>`
  : host("world", "world.html", 0, DUR, 1, "graphics", 1)}
${host("overlay", "overlay.html", 0, DUR, 2, "graphics", 2)}
${sfx.map((x, i) => `      <audio id="${x.id}" src="assets/sfx/${x.src}" data-start="${x.at.toFixed(2)}" data-duration="${SFX_LEN[x.src]}" data-track-index="${4 + (i % 3)}" data-volume="${x.vol}"></audio>`).join("\n")}
    </div>
    <script>
      const vars = Object.assign(${JSON.stringify(seed)}, (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {});
      window.__REEL_VARS = vars;
      if (vars.accentColor) document.documentElement.style.setProperty("--accent", vars.accentColor);
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`;

writeFileSync("compositions/overlay.html", overlay);
writeFileSync("index.html", index);
console.log("built: popout", FOOTAGE ? "footage" : "3d", "items", ITEMS.length, "sfx", sfx.length, "dur", DUR);
