#!/usr/bin/env python3
"""対話・本人語り型（REFERENCE_STYLE 型2 / CR25）を edit.json から組み立てる。元動画の音声を使う。

  ad talk <name> [--draft] [--reuse-video]

edit.json の segments（元動画の使用区間）を順につなぐ。
- who: nakamura … 元の音声を使う / satsuei … 撮影者の声。音声はミュートし、余白（尺）とテロップだけ残す
- グリーンバックはクロマキーで指定背景に差し替え（HDR は avconvert で SDR 化）
- テロップは CR25 準拠：太いゴシック・白＋やわらかい影（太フチなし）・2行は左右にずらす・
  強調は黄、数字は大きく、赤、モノクロ＋紫、撮影者の言葉は金帯の縦書き、キーメッセージは黄の縦書き、赤いCTA＋矢印
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ad  # noqa: E402

W, H, FPS = ad.W, ad.H, ad.FPS
SW, SH = 1440, 2560


def markup(text: str) -> str:
    out = []
    for ln in text.split("/"):
        h = escape(ln)
        h = re.sub(r"#(.+?)#", r'<span class="big">\1</span>', h)
        h = re.sub(r"\*(.+?)\*", r'<span class="y">\1</span>', h)
        h = re.sub(r"!(.+?)!", r'<span class="r">\1</span>', h)
        h = re.sub(r"\^(.+?)\^", r'<span class="g">\1</span>', h)   # ^語^ … 明るい緑
        out.append(f'<div class="ln">{h}</div>')
    return "".join(out)


def plain(t: str) -> str:
    return re.sub(r"[*!#/|^~]", "", t)


def units(line: str) -> float:
    n, big = 0.0, False
    for c in line:
        if c == "#":
            big = not big
            continue
        if c in "*!^":
            continue
        n += (0.58 if c.isascii() else 1.0) * (1.45 if big else 1.0)
    return n


def fit(text: str, base: int, width: int) -> int:
    return int(min(base, width / (max(units(l) for l in text.split("/")) + 0.3)))


def frames(t: float) -> float:
    return round(round(t * FPS) / FPS, 4)


FG_SCALE, HEAD_Y = 1.15, 0.16   # 人物の固定構図：1.15倍・頭頂を画面上から16%に（人物＋机で画面の約2/3）
SRC_HEAD_Y = 0.20                # 元映像（三脚固定）での頭頂の位置


def sdr_clip(src: Path, a: float, dur: float, cache: Path) -> Path:
    """iPhone の HDR を avconvert で SDR 4K に。区間ごとにキャッシュ（背景違いで使い回す）。"""
    out = cache / f"sdr_{a:.2f}_{dur:.2f}.mp4" if src.stem == "IMG_1004" else cache / f"sdr_{src.stem}_{a:.2f}_{dur:.2f}.mp4"
    if not out.exists():
        ad.run(["avconvert", "-s", src, "-o", out, "-p", "Preset3840x2160", "--start", f"{a:.3f}",
                "--duration", f"{dur + 0.25:.3f}", "--replace"], stdout=subprocess.DEVNULL)
    return out


def bg_filter(bg: dict, bg_size: tuple[int, int]) -> str:
    """背景を縦長キャンバスに配置。fit=natural は拡大せずに下端合わせ（物の大きさを実寸に近く保つ）。
    blur=0 ならぼかさない。crop_top で上部（透かし等）を落とす。"""
    blur = bg.get("blur", 2.5)
    tail = (f",gblur=sigma={blur}" if blur else "") + f",eq=brightness={bg.get('brightness', 0.02)}:saturation=1.03" + \
        (f",{bg['grade']}" if bg.get("grade") else "") + "[bg];"
    if bg.get("fit") == "natural":
        import math
        w, h = bg_size
        sc = max(SW / w, SH / h) + 0.002
        sw, sh = math.ceil(w * sc), math.ceil(h * sc)
        x = int(min(max(bg.get("vx", 0.5) * sw - SW / 2, 0), sw - SW))
        return f"[1:v]scale={sw}:{sh}:flags=lanczos,crop={SW}:{SH}:{x}:{sh - SH}" + tail
    ct = bg.get("crop_top", 0.0)
    return (f"[1:v]crop=iw:ih*{1 - ct:.3f}:0:ih*{ct:.3f},scale={SW}:{SH}:force_original_aspect_ratio=increase,"
            f"crop={SW}:{SH}" + tail)


def head_pos(clip: Path, at_end: bool, green: str, robust: bool = False) -> tuple[float, float]:
    """クロマキーの切り抜きから頭頂の高さと頭の左右中心を測る（画面に対する割合）。
    robust=True は顔の中央の帯だけで測る（背景の端に明るいムラがあり、切り抜きに少し残っても頭頂を誤認しない）。"""
    w, h = 270, 480
    seek = ["-sseof", "-0.12"] if at_end else ["-ss", "0.05"]
    raw = subprocess.run(["ffmpeg", "-v", "error", *seek, "-i", str(clip), "-frames:v", "1", "-vf",
                          f"scale={w}:{h},format=yuva444p,chromakey=color={green}:similarity=0.08:blend=0.04,alphaextract",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    if robust:
        c0, c1 = int(w * 0.33), int(w * 0.67)
        rows = [[x for x in range(c0, c1) if raw[y * w + x] > 128] for y in range(h)]
        top = next(y for y in range(h) if len(rows[y]) >= 18)
        band = [x for y in range(top, min(h, top + 60)) for x in rows[y]]
        return top / h, sum(band) / len(band) / w
    rows = [[x for x in range(w) if raw[y * w + x] > 128] for y in range(h)]
    top = next(y for y in range(h) if len(rows[y]) > 8)
    band = [x for y in range(top, min(h, top + 60)) for x in rows[y]]
    return top / h, sum(band) / len(band) / w


def align_offsets(sdrs: list[Path], green: str, pull: float = 0.1, ylim: float = 0.02,
                  xlim: float = 0.075, robust: bool = False,
                  norm: list[tuple[float, float, float]] | None = None) -> list[tuple[float, float]]:
    """カクカク対策：各カットの頭の位置を、直前のカットの終わりの位置にそろえるずらし量（画面に対する割合）。
    ずれが積み重ならないよう、全体の中央値へ pull の割合で引き戻す。
    上下は机のずれが目立たないよう ±ylim まで、左右は人物の映像のはみ出し幅（±xlim）まで。"""
    import statistics
    st = [head_pos(f, False, green, robust) for f in sdrs]
    en = [head_pos(f, True, green, robust) for f in sdrs]
    if norm:  # 素材ごとに拡大率・頭の基準位置が違うので、最終的な画面上の位置（画面に対する割合）に換算してそろえる
        cv = lambda p_, n_: ((p_[0] - n_[0]) * n_[1], (p_[1] - 0.5) * n_[2])  # noqa: E731
        st = [cv(p_, n_) for p_, n_ in zip(st, norm)]
        en = [cv(p_, n_) for p_, n_ in zip(en, norm)]
    my = statistics.median((a[0] + b[0]) / 2 for a, b in zip(st, en))
    mx = statistics.median((a[1] + b[1]) / 2 for a, b in zip(st, en))
    offs: list[tuple[float, float]] = []
    for i in range(len(sdrs)):
        mean_y, mean_x = (st[i][0] + en[i][0]) / 2, (st[i][1] + en[i][1]) / 2
        if i == 0:
            oy, ox = my - mean_y, mx - mean_x
        else:
            ty, tx = en[i - 1][0] + offs[-1][0], en[i - 1][1] + offs[-1][1]
            oy = (1 - pull) * (ty - st[i][0]) + pull * (my - mean_y)
            ox = (1 - pull) * (tx - st[i][1]) + pull * (mx - mean_x)
        offs.append((max(-ylim, min(ylim, oy)), max(-xlim, min(xlim, ox))))
    return offs


def gray_frames(clip: Path, last: bool = False):
    """解析用に 270×480 のグレースケールで全コマ（last=True なら末尾付近だけ）を読む。"""
    import numpy as np
    w, h = 270, 480
    seek = ["-sseof", "-0.2"] if last else []
    raw = subprocess.run(["ffmpeg", "-v", "error", *seek, "-i", str(clip), "-vf", f"fps={FPS},scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def track_motion(clip: Path, ref) -> list[tuple[float, float]]:
    """手ぶれ補正用：机とPC（画面下側。動かないもの）の位置を、基準コマとの位相相関でコマごとに測る。
    戻り値は「基準に重ねるために動かす量」（画面に対する割合・下/右が正）。5コマの移動平均でならす。"""
    import numpy as np
    h, w = ref.shape
    y0, y1 = int(h * 0.5), int(h * 0.92)
    win = np.outer(np.hanning(y1 - y0), np.hanning(w))
    def prep(fr):
        r = fr[y0:y1]
        return np.fft.fft2((r - r.mean()) * win)
    R = prep(ref)
    out = []
    for fr in gray_frames(clip):
        X = R * np.conj(prep(fr))
        c = np.fft.ifft2(X / (np.abs(X) + 1e-6)).real
        y, x = np.unravel_index(np.argmax(c), c.shape)
        def sub(l, m, r):
            return (l - r) / (2 * (l - 2 * m + r) + 1e-9)
        dy = y + sub(c[y - 1, x], c[y, x], c[(y + 1) % c.shape[0], x])
        dx = x + sub(c[y, x - 1], c[y, x], c[y, (x + 1) % c.shape[1]])
        dy -= c.shape[0] if dy > c.shape[0] / 2 else 0
        dx -= c.shape[1] if dx > c.shape[1] / 2 else 0
        out.append((dy / h, dx / w))
    a = np.array(out)
    k = 5
    pad = np.pad(a, ((k // 2, k // 2), (0, 0)), mode="edge")
    sm = np.stack([np.convolve(pad[:, j], np.ones(k) / k, mode="valid") for j in range(2)], axis=1)
    return [tuple(v) for v in sm]


def per_frame(base: int, vals: list[int]) -> str:
    """コマ番号 n ごとの値を overlay の式に（段差の足し合わせ。入れ子にしないので長くても通る）。"""
    terms, prev = [str(base + vals[0])], vals[0]
    for n, v in enumerate(vals[1:], 1):
        if v != prev:
            terms.append(f"{v - prev:+d}*gte(n,{n})")
            prev = v
    return "".join(terms)


SATSUEI_CHAIN = ("highpass=f=90,afftdn=nr=10:nf=-55,equalizer=f=250:t=q:w=1.2:g=-2,"
                 "equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=3:attack=8:release=160,"
                 "aecho=0.85:0.5:22|41:0.10|0.06")  # カメラの後ろにいる距離感を少しだけ足す


def satsuei_clip(p: ad.Project, spec: dict, s: dict, work: Path) -> tuple[Path, float]:
    """後撮りの撮影者の声：指定区間を切り出し → ノイズ除去・音質調整・軽い部屋鳴り → 中村さんより少し小さく(-26LUFS)。"""
    au = s["audio"]
    tag = f"{Path(au['file']).stem}_" if au.get("file") else ""
    out = work / f"satsuei_{tag}{au['start']:.2f}.wav"
    if not out.exists():
        src = p.dir / (au.get("file") or spec["satsuei_audio"])
        ad.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{au['start']:.3f}", "-to", f"{au['end']:.3f}", "-i", src,
                "-af", SATSUEI_CHAIN + ",loudnorm=I=-26:TP=-6:LRA=7,afade=t=in:d=0.02,areverse,afade=t=in:d=0.08,areverse",
                "-ac", "1", "-ar", "48000", out])
    return out, ad.ffprobe_duration(out)


def build_segments(p: ad.Project, spec: dict, work: Path, bg: dict) -> list[dict]:
    src = p.dir / spec["video"]
    green = spec.get("green", "0x78B23A")
    cache = p.edit / "talk_sdr"
    cache.mkdir(exist_ok=True)
    fr = spec.get("framing", {})  # 素材ごとの構図（立ち撮りなど）。scale / head_y / src_head_y
    sc = fr.get("scale", FG_SCALE)
    fw, fh = int(SW * sc) // 2 * 2, int(SH * sc) // 2 * 2
    fx, fy = (SW - fw) // 2, int(fr.get("head_y", HEAD_Y) * SH - fr.get("src_head_y", SRC_HEAD_Y) * fh)

    def geo(seg: dict) -> tuple[int, int, int, int]:
        """素材ごとの構図（source_framing）。撮影の立ち位置・距離が素材で違うとき、人物の大きさと頭の高さをそろえる。"""
        o = (spec.get("source_framing") or {}).get(Path(seg.get("video") or spec["video"]).stem)
        if not o:
            return fw, fh, fx, fy
        f = {**fr, **o}
        w_, h_ = int(SW * f.get("scale", FG_SCALE)) // 2 * 2, int(SH * f.get("scale", FG_SCALE)) // 2 * 2
        return w_, h_, (SW - w_) // 2, int(f.get("head_y", HEAD_Y) * SH - f.get("src_head_y", SRC_HEAD_Y) * h_)
    bg_file = p.dir / bg["file"]
    bg_size = tuple(int(v) for v in subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(bg_file)],
        capture_output=True, text=True).stdout.strip().split(","))
    durs = [frames(b - a) for a, b in (s["v"] for s in spec["segments"])]
    sdrs = [sdr_clip(p.dir / s["video"] if s.get("video") else src, s["v"][0], d, cache)
            for s, d in zip(spec["segments"], durs)]
    canvas_offs = bool(spec.get("robust_head"))  # True：ずらし量は画面（キャンバス）に対する割合
    if spec.get("align", True) and canvas_offs:
        nm = []
        for sg in spec["segments"]:
            fw_, fh_, _, _ = geo(sg)
            o_ = (spec.get("source_framing") or {}).get(Path(sg.get("video") or spec["video"]).stem, {})
            nm.append(({**fr, **o_}.get("src_head_y", SRC_HEAD_Y), fh_ / SH, fw_ / SW))
        offs = align_offsets(sdrs, green, ylim=0.03, xlim=0.04, robust=True, norm=nm)
    elif spec.get("align", True):
        offs = align_offsets(sdrs, green)
    else:
        offs = [(0.0, 0.0)] * len(sdrs)
    # なめらか化（smooth.from 以降）：手ぶれ補正で机とPCを元の撮影の位置に固定する。
    # 机ごと動かす頭合わせは使わず、カットのつなぎ目はディゾルブ（render_one）でならす
    sm = spec.get("smooth") or {}
    k0 = sm.get("from", len(sdrs))
    hx = (fw - SW) // 2 - 2
    stab: dict[int, list[tuple[int, int]]] = {}
    if sm.get("stabilize") and k0 < len(sdrs):
        import statistics
        ref = gray_frames(sdrs[k0 - 1], last=True)[-1]
        tr = {i: track_motion(sdrs[i], ref) for i in range(k0, len(sdrs))}
        # 直前のカット（元の撮影）の頭合わせのずらし量も足して、つなぎ目で机が跳ねないように。
        # 左右は人物の映像のはみ出し幅に収まる範囲でだけ合わせる
        lim = hx / fw
        xs = [v[1] for t_ in tr.values() for v in t_]
        cx = max(-lim - min(xs), min(lim - max(xs), offs[k0 - 1][1])) if max(xs) - min(xs) < 2 * lim \
            else -statistics.median(xs)
        cy = offs[k0 - 1][0]
        for i, t_ in tr.items():
            stab[i] = [(int((dy + cy) * fh), int(max(-hx, min(hx, (dx + cx) * fw)))) for dy, dx in t_]
            offs[i] = (0.0, 0.0)
        ad.save_json(work / "stab.json", {str(i): v for i, v in stab.items()})
    ad.save_json(work / "align.json", [{"dy": round(a, 4), "dx": round(b, 4)} for a, b in offs])

    def video_fc(i: int, n0: int = 0) -> str:
        dy, dx = offs[i]
        fw, fh, fx, fy = geo(spec["segments"][i])
        hx = (fw - SW) // 2 - 2
        ox = int(max(-hx, min(hx, dx * (SW if canvas_offs else fw))))
        oy = int(dy * (SH if canvas_offs else fh))
        if i in stab:
            tr_ = stab[i][n0:] or stab[i][-1:]
            pos = f"x='{per_frame(fx, [v[1] for v in tr_])}':y='{per_frame(fy, [v[0] for v in tr_])}':eval=frame"
        else:
            pos = f"{fx + ox}:{fy + oy}"
        return (bg_filter(bg, bg_size) +
                f"[0:v]fps={FPS},scale={fw}:{fh},format=yuva444p,"
                f"chromakey=color={green}:similarity=0.08:blend=0.04,"
                f"despill=type=green:mix=0.6:expand=0.1,"
                f"{spec.get('fg_grade', 'eq=brightness=0.05:contrast=1.04:saturation=1.04,colorbalance=rm=0.02:bm=-0.01')}[fg];"
                f"[bg][fg]overlay={pos}:shortest=1,format=yuv420p[v]")

    xf = int(sm.get("xfade", 0))
    segs, t = [], 0.0
    for i, s in enumerate(spec["segments"]):
        dur, sdr = durs[i], sdrs[i]
        out = work / f"seg_{i:02d}.mp4"
        # 使い回しは「素材・区間・ずらし量・最後かどうか・撮影者音声」が前回と同じときだけ（番号ずれで別区間を流用しない）
        key = json.dumps([s.get("video"), s["v"], s["who"], s.get("audio"), s.get("audio_file"), offs[i], i == len(spec["segments"]) - 1,
                          spec.get("framing"), spec.get("source_framing"), spec.get("fg_grade")], sort_keys=True)
        meta = out.with_suffix(".key")
        if i in stab or not out.exists() or not meta.exists() or meta.read_text() != key:
            fc = video_fc(i)
            last = i == len(spec["segments"]) - 1
            fade = f"afade=t=in:d=0.03,afade=t=out:st={max(0, dur - (0.4 if last else 0.04)):.3f}:d={0.4 if last else 0.04}"
            if s["who"] == "satsuei" and s.get("audio"):  # 後撮りした撮影者の声を、少し間を空けて置く
                clip, _ = satsuei_clip(p, spec, s, work)
                lead = int(s["audio"].get("lead", 0.25) * 1000)
                amap = ["-i", clip]
                fc += f";[2:a]adelay={lead},apad=whole_dur={dur:.4f},aformat=channel_layouts=stereo[a]"
                aflt = ["-map", "[a]"]
            elif s["who"] == "satsuei":  # 撮影者の声は後で入れる → 無音の余白
                amap = ["-f", "lavfi", "-t", f"{dur:.4f}", "-i", "anullsrc=r=48000:cl=stereo"]
                aflt = ["-map", "2:a"]
            elif s.get("audio_file"):  # 声だけ差し替え（言い間違いを別テイクの音で直したもの。区間の頭＝ファイルの頭）
                amap, aflt = ["-i", p.dir / s["audio_file"]], ["-map", "2:a", "-af", fade]
            else:
                amap, aflt = [], ["-map", "0:a:0", "-af", fade]
            ad.run(["ffmpeg", "-y", "-v", "error", "-i", sdr, "-loop", "1", "-i", bg_file, *amap,
                    "-filter_complex", fc, "-map", "[v]", *aflt, "-t", f"{dur:.4f}",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-g", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out])
            meta.write_text(key)
        seg = {**s, "i": i, "at": round(t, 4), "len": dur, "file": out}
        if xf and k0 <= i + 1 < len(spec["segments"]):  # 次のカットへ重ねる分：この区間の続き xf コマ
            tail = work / f"tail_{i:02d}.mp4"
            n0 = round(dur * FPS)
            ad.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{dur:.4f}", "-i", sdr, "-loop", "1", "-i", bg_file,
                    "-filter_complex", video_fc(i, n0), "-map", "[v]", "-frames:v", str(xf), "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "17", tail])
            seg["tail"] = tail
        segs.append(seg)
        t += dur
    return segs


def caption_parts(segs: list[dict], words: list[dict]) -> None:
    """'|' で区切ったテロップを、元動画の単語時刻（区間内）の文字位置に合わせて出す。撮影者区間は均等割り。"""
    for s in segs:
        a, b = s["v"]
        parts = s["telop"].split("|")
        if s.get("_words"):  # 別素材の区間・後撮りの撮影者の声は、区間ごとの文字起こしを使う
            toks = s["_words"]
        elif s["who"] == "nakamura":
            toks = [w for w in words if a - 0.05 <= w["start"] < b]
        else:
            toks = s.get("_words", [])  # 後撮りの撮影者の声があれば、その単語時刻に合わせる
        text, times = ad.char_times(toks) if toks else ("", [])
        keep = [k for k, c in enumerate(text) if c not in ad.PUNCT]
        tot = sum(len(ad.norm(plain(x))) for x in parts) or 1
        acc, out = 0, []
        for x in parts:
            frac = acc / tot
            if acc == 0:
                st = 0.0
            elif keep:
                st = times[keep[min(len(keep) - 1, int(frac * len(keep)))]] - a
            else:
                st = frac * s["len"]
            out.append({"text": x, "start": round(s["at"] + max(0.0, st), 3)})
            acc += len(ad.norm(plain(x)))
        for k, o in enumerate(out):
            o["end"] = out[k + 1]["start"] if k + 1 < len(out) else round(s["at"] + s["len"], 3)
        s["parts"] = out


LOOK: dict = {}  # edit.json の look / cta_color（render_one で設定）


def compose(p: ad.Project, segs: list[dict], total: float, base: Path, audio: Path,
            hf: Path | None = None, media_start: float = 0.0) -> None:
    hf = hf or p.hf
    if hf.exists():
        shutil.rmtree(hf)
    (hf / "fonts").mkdir(parents=True)
    (hf / "vendor").mkdir()
    shutil.copy2(ad.STUDIO / "fonts/NotoSansJP-Variable.ttf", hf / "fonts/noto.ttf")
    shutil.copy2(ad.STUDIO / "templates/vendor/gsap.min.js", hf / "vendor/gsap.min.js")
    shutil.copy2(base, hf / "base.mp4")
    shutil.copy2(audio, hf / "voice.m4a")
    ad.save_json(hf / "hyperframes.json", {"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                          "paths": {"assets": "assets"}})
    ad.save_json(hf / "meta.json", {"id": p.name, "name": p.name})

    els, js, caps = [], [], []
    for s in segs:
        sty, ls, le = s.get("style", "normal"), s["at"], round(s["at"] + s["len"], 3)
        cr11 = LOOK.get("look") == "cr11"
        if cr11:  # 自然な会話劇（参考：退職スマイルCR11）：寄りの演出・白黒はなし。カメラの寄り／引きの切り替えだけ
            js.append(f'tl.set("#base",{{scale:{s.get("cam", 1.0)}}},{ls:.3f});')
            s = {k: v for k, v in s.items() if k != "punch"}
            if sty == "mono":
                sty = "normal"
        if "punch" in s:  # パワーワードの瞬間だけ顔に向かってグッと寄り、区間の終わりで戻す
            pt = s["parts"][min(s["punch"], len(s["parts"]) - 1)]["start"]
            js.append(f'tl.fromTo("#base",{{scale:1}},{{scale:1.2,duration:0.3,ease:"power2.out"}},{pt:.3f});')
            js.append(f'tl.set("#base",{{scale:1}},{le:.3f});')
        if sty == "mono":
            js.append(f'tl.set("#base",{{filter:"grayscale(1) contrast(1.08)"}},{ls:.3f});')
            js.append(f'tl.set("#base",{{filter:"none"}},{le:.3f});')
        cr12 = LOOK.get("look") == "cr12b"
        if cr12 and sty in ("quote", "tate"):  # 縦横が行き来すると読みにくい（上司FB）→ 本編は横書きにそろえる
            sty = {"tate": "yellow", "quote": "normal"}[sty]
        for k, part in enumerate(s["parts"]):
            st, du = part["start"], max(0.2, part["end"] - part["start"])
            eid = f"s{s['i']}_{k}"
            txt = part["text"]
            if cr11 and sty == "flow":  # 並べる語は、ピンクのチェック付きリストで1つずつ出して残す
                n = len(s["parts"])
                du = max(0.2, le - st)
                els.append(f'<div id="{eid}" class="clip layer" data-start="{st:.3f}" data-duration="{du:.3f}" '
                           f'data-track-index="2"><div class="chk" style="top:{860 - (n - 1) * 52 + k * 104}px">'
                           f'<span class="ck">✓</span>{escape(plain(txt))}</div></div>')
                js.append(f'tl.fromTo("#{eid} .chk",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.2}},{st:.3f});')
            elif cr11:  # 字幕：画面の真ん中に横いっぱいの半透明の帯、細めの白文字・大事な語だけピンクの太字
                t1 = txt.replace("~", "").replace("/", "")
                if s["i"] == 0 and k == 0 and LOOK.get("title"):
                    t_end = LOOK.get("title_dur", 1.2)
                    du, st = max(0.2, st + du - t_end), max(st, t_end)
                fs = fit(t1, 52, W - 110)
                els.append(f'<div id="{eid}" class="clip layer" data-start="{st:.3f}" data-duration="{du:.3f}" '
                           f'data-track-index="2"><div class="band"><div class="bt" style="font-size:{fs}px">'
                           f'{markup(t1)}</div></div></div>')
            elif cr12 and sty == "hook":  # 冒頭：CR12b のように大きな黄色の縦書きを右側に。0秒から出す
                cols = txt.replace("~", "/").split("/")
                fs = int(min(124, 1250 / (max(len(plain(c)) for c in cols) + 0.5)))
                if "~" in txt:  # 「前~後」：縦書きの読む順（右→左）に、前半を右・後半を左へ分けて置く（右を先に出す）
                    lt, rt = txt.split("~", 1)
                    inner = (f'<div class="hookv" style="font-size:{fs}px">{markup(lt)}</div>'
                             f'<div class="hookv hl" style="font-size:{fs}px">{markup(rt)}</div>')
                else:
                    inner = f'<div class="hookv" style="font-size:{fs}px">{markup(txt)}</div>'
                els.append(f'<div id="{eid}" class="clip layer" data-start="{st:.3f}" data-duration="{du:.3f}" '
                           f'data-track-index="2">{inner}</div>')
                js.append(f'tl.fromTo("#{eid} .ln",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.18,'
                          f'stagger:0.22,ease:"back.out(2)"}},{st:.3f});')
            elif sty == "flow":  # 「A|B|C」を1つずつ、真ん中寄りに左上→右下へ階段状に流し入れ、区間の終わりまで残す
                n = len(s["parts"])
                fs = fit(txt, 112, W - 160)
                top = 900 - (n - 1) * 75 + k * 150
                left = 130 + k * (W - 260 - units(plain(txt)) * fs) / max(1, n - 1)
                du = max(0.2, le - st)
                els.append(f'<div id="{eid}" class="clip layer" data-start="{st:.3f}" data-duration="{du:.3f}" '
                           f'data-track-index="2"><div class="flow" style="top:{top}px;left:{left:.0f}px">'
                           f'<div class="blk" style="font-size:{fs}px">{markup(txt)}</div></div></div>')
                js.append(f'tl.fromTo("#{eid} .flow",{{x:-140,opacity:0}},{{x:0,opacity:1,duration:0.22,'
                          f'ease:"power3.out"}},{st:.3f});')
            elif sty == "bubble":  # 共感：中村さんの横に吹き出しで「わかります」＋ゆっくり寄る
                fs = fit(txt, 96, 560)
                els.append(f'<div id="{eid}" class="clip layer" data-start="{st:.3f}" data-duration="{du:.3f}" '
                           f'data-track-index="2"><div class="bubble"><div style="font-size:{fs}px">{markup(txt)}</div></div></div>')
                js.append(f'tl.fromTo("#{eid} .bubble",{{scale:0.3,opacity:0,rotation:-10}},{{scale:1,opacity:1,rotation:-4,'
                          f'duration:0.3,ease:"back.out(2.6)"}},{st:.3f});')
                js.append(f'tl.fromTo("#base",{{scale:1}},{{scale:1.1,duration:{max(0.3, le - ls):.3f},ease:"sine.out"}},{ls:.3f});')
                js.append(f'tl.set("#base",{{scale:1}},{le:.3f});')
            elif sty in ("quote", "tate"):
                cols = txt.split("/")
                fs = int(min(104 if sty == "tate" else 78, 1180 / (max(len(plain(c)) for c in cols) + 0.5)))
                els.append(f'<div id="{eid}" class="clip layer" data-start="{st:.3f}" data-duration="{du:.3f}" '
                           f'data-track-index="2"><div class="{sty}" style="font-size:{fs}px">{markup(txt)}</div></div>')
                js.append(f'tl.fromTo("#{eid} .ln",{{opacity:0,y:-24}},{{opacity:1,y:0,duration:0.22,stagger:0.25}},{st:.3f});')
            else:
                base_fs = {"hook": 100, "red": 104, "mono": 96}.get(sty, 90)
                if cr12:
                    base_fs = int(base_fs * 1.2)  # 1つ1つ目立たせる：2割大きく
                fs = fit(txt, base_fs, W - 100)
                lines = txt.split("/")
                cls = "cap" + (" stag" if len(lines) == 2 else "") + {"yellow": " yel", "red": " red", "mono": " mono"}.get(sty, "")
                ctop = f' style="top:{s["cap_top"]}px"' if s.get("cap_top") else ""
                els.append(f'<div id="{eid}" class="clip layer" data-start="{st:.3f}" data-duration="{du:.3f}" '
                           f'data-track-index="2"><div class="{cls}"{ctop}><div class="blk" style="font-size:{fs}px">'
                           f'{markup(txt)}</div></div></div>')
                if cr12:  # 毎回ポンと弾んで出る（効果音と合わせる）
                    js.append(f'tl.fromTo("#{eid} .blk",{{scale:0.82,opacity:0}},{{scale:1,opacity:1,duration:0.16,'
                              f'ease:"back.out(2.4)"}},{st:.3f});')
                elif sty in ("red", "hook") and k == len(s["parts"]) - 1:
                    js.append(f'tl.fromTo("#{eid} .blk",{{scale:0.8,opacity:0}},{{scale:1,opacity:1,duration:0.16,'
                              f'ease:"back.out(2)"}},{st:.3f});')
            caps.append({"start": st, "end": round(st + du, 3), "hook": sty == "hook",
                         "who": s["who"], "text": plain(txt.replace("/", "\n"))})
        if s.get("disclaimer") and not cr11:
            els.append(f'<div id="d{s["i"]}" class="clip layer" data-start="{ls:.3f}" data-duration="{le - ls:.3f}" '
                       f'data-track-index="5"><div class="disc">{escape(s["disclaimer"])}</div></div>')
        if sty == "cta":
            els.append(f'<div id="c{s["i"]}" class="clip layer" data-start="{ls:.3f}" data-duration="{le - ls:.3f}" '
                       f'data-track-index="4"><div class="ctabox"{(' style="background:' + s["cta_color"] + '"') if s.get("cta_color") else ""}>{markup(s["cta"])}</div>'
                       f'<div class="arrows"><span>↓</span><span>↓</span><span>↓</span></div></div>')
            js.append(f'tl.fromTo("#c{s["i"]} .ctabox",{{scale:0.85,opacity:0}},{{scale:1,opacity:1,duration:0.18}},{ls:.3f});')
            js.append(f'tl.fromTo("#c{s["i"]} .arrows span",{{y:0}},{{y:14,duration:0.28,yoyo:true,'
                      f'repeat:{max(1, int((le - ls) / 0.56))},stagger:0.07,ease:"sine.inOut"}},{ls + 0.15:.3f});')
        if s.get("logo"):  # ロゴ画像（テロップの下）。logo: {"file", "y", "w"}
            lg = s["logo"]
            src_logo = p.dir / lg["file"]
            shutil.copy2(src_logo, hf / src_logo.name)
            els.append(f'<div id="lg{s["i"]}" class="clip layer" data-start="{ls:.3f}" data-duration="{le - ls:.3f}" '
                       f'data-track-index="4"><div class="logo" style="top:{lg.get("y", 1240)}px">'
                       f'<img src="{src_logo.name}" style="width:{lg.get("w", 190)}px;display:block"></div></div>')
            js.append(f'tl.fromTo("#lg{s["i"]} .logo img",{{scale:0.5,opacity:0}},{{scale:1,opacity:1,duration:0.25,'
                      f'ease:"back.out(2.4)"}},{ls + 0.1:.3f});')
        if sty == "card":
            sub, title = (s["card"].split("/") + [""])[:2]
            els.append(f'<div id="k{s["i"]}" class="clip layer" data-start="{ls:.3f}" data-duration="{le - ls:.3f}" '
                       f'data-track-index="4"><div class="card"><div class="sub">{escape(sub)}</div>'
                       f'<div class="ttl">{escape(title)}</div></div></div>')
            js.append(f'tl.fromTo("#k{s["i"]} .card",{{scale:0.4,opacity:0,rotation:-12}},{{scale:1,opacity:1,rotation:-3,'
                      f'duration:0.35,ease:"back.out(2.2)"}},{ls:.3f});')

    CR12_CSS = (".blk { transform: none !important; text-shadow: 0 0 3px rgba(0,0,0,1), 0 0 7px rgba(0,0,0,.9), "
                "0 0 16px rgba(0,0,0,.6), 0 6px 14px rgba(0,0,0,.6) !important; } .big { transform: none; }"
                if LOOK.get("look") == "cr12b" else "")
    CTA_BG = LOOK.get("cta_color", "#E8383D")
    if LOOK.get("look") == "cr11":
        if LOOK.get("title") and media_start < 0.01:  # 冒頭（最初のパートだけ）：ぼかした映像の上に、ピンクの太い題字（約1秒）
            td = LOOK.get("title_dur", 1.2)
            els.append(f'<div id="ttlc" class="clip layer" data-start="0" data-duration="{td:.3f}" data-track-index="6">'
                       f'<div class="ttlcard">{markup(LOOK["title"])}</div></div>')
            js.append('tl.fromTo("#ttlc .ttlcard",{scale:1.5,opacity:0,filter:"blur(10px)"},'
                      '{scale:1,opacity:1,filter:"blur(0px)",duration:0.22,ease:"power2.out"},0);')
            js.append(f'tl.fromTo("#base",{{filter:"blur(16px)"}},{{filter:"blur(0px)",duration:0.45}},{td - 0.4:.3f});')
        if LOOK.get("notice"):  # 左上の小さな注意書き（全編）
            els.append(f'<div id="ntc" class="clip layer" data-start="0" data-duration="{total:.3f}" data-track-index="7">'
                       f'<div class="notice">{"<br>".join(escape(x) for x in LOOK["notice"].split("/"))}</div></div>')
        CR12_CSS += """
.band { position: absolute; left: 0; right: 0; top: 880px; background: rgba(62,62,62,.55); padding: 14px 20px 16px;
  display: flex; justify-content: center; }
.bt { color: #fff; font-weight: 500; letter-spacing: .08em; line-height: 1.25; text-align: center;
  text-shadow: 0 1px 3px rgba(0,0,0,.35); }
.bt .y, .bt .r, .bt .big { color: #FF5C98; font-weight: 900; font-size: 1.08em; transform: none;
  text-shadow: 0 0 2px #fff, 0 0 3px #fff, 0 1px 4px rgba(0,0,0,.25); }
.bt .g { color: #4BE07A; font-weight: 800; }
.ttlcard { position: absolute; left: 50px; top: 760px; color: #F2386E; font-weight: 900; font-size: 150px;
  line-height: 1.12; letter-spacing: -.02em;
  text-shadow: 0 0 0 #5B0B25, 3px 3px 0 #5B0B25, -3px 3px 0 #5B0B25, 3px -3px 0 #5B0B25, -3px -3px 0 #5B0B25,
    0 0 10px #fff, 0 0 14px #fff, 0 0 18px #fff; }
.notice { position: absolute; left: 34px; top: 46px; color: #fff; font-size: 21px; font-weight: 500; line-height: 1.35;
  text-shadow: 0 1px 3px rgba(0,0,0,.6); }
.chk { position: absolute; left: 90px; color: #FF5C98; font-weight: 900; font-size: 66px; letter-spacing: .02em;
  text-shadow: 0 0 3px #fff, 0 0 6px #fff, 0 2px 8px rgba(0,0,0,.25); display: flex; align-items: center; gap: 22px; }
.chk .ck { display: inline-flex; width: 68px; height: 68px; border-radius: 50%; background: #FF5C98; color: #fff;
  font-size: 48px; align-items: center; justify-content: center; text-shadow: none; box-shadow: 0 2px 8px rgba(0,0,0,.25); }
"""
    html = f"""<!doctype html>
<html lang="ja" data-resolution="{'landscape' if W > H else 'portrait'}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="vendor/gsap.min.js"></script>
<style>
@font-face {{ font-family: "Noto"; src: url("fonts/noto.ttf") format("truetype"); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; font-family: "Noto", sans-serif; }}
#base {{ position: absolute; inset: 0; width: {W}px; height: {H}px; object-fit: cover; transform-origin: 50% 24%; }}
.layer {{ position: absolute; inset: 0; pointer-events: none; }}
.cap {{ position: absolute; left: 60px; right: 60px; top: 1020px; display: flex; justify-content: center; }}
.blk {{ display: inline-flex; flex-direction: column; align-items: center; color: #fff; font-weight: 900;
  transform: skewX(-8deg);
  line-height: 1.22; letter-spacing: -0.01em;
  /* 縁取り(text-stroke)は使わない：Noto Sans JP は字形が部品の重なりでできていて、縁取りが継ぎ目の線として出てしまう */
  text-shadow: 0 0 2px rgba(0,0,0,1), 0 0 5px rgba(0,0,0,.85), 0 0 12px rgba(0,0,0,.5), 0 5px 12px rgba(0,0,0,.55); }}
.stag .blk .ln:first-child {{ align-self: flex-start; }}
.stag .blk .ln:last-child {{ align-self: flex-end; }}
.ln {{ white-space: nowrap; }}
.y, .yel .blk {{ color: #FFE600; }}
.big {{ display: inline-block; color: #FFE600; font-size: 1.45em; transform: skewX(-6deg); line-height: 1; }}
.r, .red .blk {{ color: #FF2B2B; }}
.g {{ color: #2BEA62; }}
.mono .blk {{ color: #A95CFF; }}
.quote {{ position: absolute; right: 80px; top: 300px; writing-mode: vertical-rl; color: #fff; font-weight: 900;
  line-height: 1.12; text-shadow: 0 2px 6px rgba(0,0,0,.6); }}
.quote .ln {{ background: rgba(176,140,40,.92); padding: 14px 6px; margin-left: 10px; }}
.tate {{ position: absolute; right: 70px; top: 280px; writing-mode: vertical-rl; color: #FFE600; font-weight: 900;
  line-height: 1.08;
  text-shadow: 0 0 2px rgba(0,0,0,1), 0 0 5px rgba(0,0,0,.85), 0 0 12px rgba(0,0,0,.5), 0 5px 12px rgba(0,0,0,.5); }}
.tate .ln {{ margin-left: 6px; }}
.hookv {{ position: absolute; right: 56px; top: 170px; writing-mode: vertical-rl; color: #FFE600; font-weight: 900;
  line-height: 1.06; text-shadow: 0 0 3px rgba(0,0,0,1), 0 0 8px rgba(0,0,0,.9), 0 0 18px rgba(0,0,0,.6), 0 6px 14px rgba(0,0,0,.6); }}
.hookv .ln {{ display: block; margin-left: 6px; transform-origin: 50% 0; }}
.hookv.hl {{ right: auto; left: 56px; }}
.flow {{ position: absolute; }}
.flow .blk {{ align-items: flex-start; }}
.bubble {{ position: absolute; right: 70px; top: 130px; background: #fff; color: #F2711C; font-weight: 900;
  padding: 18px 34px; border-radius: 60px; border: 6px solid #F2711C; box-shadow: 0 8px 20px rgba(0,0,0,.3);
  transform-origin: 10% 100%; line-height: 1.2; }}
.bubble::after {{ content: ""; position: absolute; left: 40px; bottom: -40px; border: 22px solid transparent;
  border-top: 26px solid #F2711C; border-right: 30px solid #F2711C; transform: skewX(20deg); }}
.logo {{ position: absolute; left: 50%; transform: translateX(-50%); }}
{CR12_CSS}
.ctabox {{ position: absolute; left: 130px; right: 130px; top: 1260px; background: {CTA_BG}; color: #fff;
  font-weight: 900; font-size: 50px; text-align: center; line-height: 1.3; padding: 22px 16px; border-radius: 26px;
  box-shadow: 0 8px 22px rgba(0,0,0,.3); }}
.arrows {{ position: absolute; left: 0; right: 0; top: 1440px; display: flex; justify-content: center; gap: 90px;
  color: #FFE600; font-size: 96px; font-weight: 900; text-shadow: 0 0 4px rgba(0,0,0,.9), 0 4px 10px rgba(0,0,0,.5); }}
.arrows span {{ display: inline-block; }}
.card {{ position: absolute; left: 110px; top: 1300px; width: 860px; background: #fff; border-radius: 14px;
  border-top: 22px solid #F28C28; padding: 26px 28px; box-shadow: 0 14px 30px rgba(0,0,0,.35); }}
.card .sub {{ font-size: 40px; font-weight: 800; color: #444; }}
.card .ttl {{ font-size: 104px; font-weight: 900; color: #F28C28; line-height: 1.15; margin-top: 6px; white-space: nowrap; }}
.disc {{ position: absolute; left: 0; right: 0; top: 1300px; text-align: center; color: #fff; font-size: 26px;
  font-weight: 600; text-shadow: 0 1px 4px rgba(0,0,0,.95); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{W}" data-height="{H}">
<video id="base" src="base.mp4" muted playsinline data-start="0" data-duration="{total:.3f}" data-media-start="{media_start:.3f}" data-track-index="0"></video>
<audio id="voice" src="voice.m4a" data-start="0" data-duration="{total:.3f}" data-media-start="{media_start:.3f}" data-volume="1" data-track-index="1"></audio>
{chr(10).join(els)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
    (hf / "index.html").write_text(html, encoding="utf-8")
    if hf == p.hf:  # 分割書き出し用のパートでは上書きしない（テロップ一覧は全体版だけ）
        ad.save_json(p.edit / "captions.json", caps)


def split_parts(segs: list[dict], max_len: float = 20.0) -> list[list[dict]]:
    """書き出しを分割する単位：カットの境目で、1パート max_len 秒以下に分ける。"""
    parts, cur, cur_len = [], [], 0.0
    for s in segs:
        if cur and cur_len + s["len"] > max_len:
            parts.append(cur)
            cur, cur_len = [], 0.0
        cur.append(s)
        cur_len += s["len"]
    if cur:
        parts.append(cur)
    return parts


def shifted(seg: dict, t0: float) -> dict:
    out = {**seg, "at": round(seg["at"] - t0, 4)}
    out["parts"] = [{**x, "start": round(x["start"] - t0, 3), "end": round(x["end"] - t0, 3)} for x in seg["parts"]]
    return out


def render_parts(p: ad.Project, segs: list[dict], total: float, base: Path, audio: Path, work: Path,
                 draft: bool) -> Path:
    """8GB 環境ではおよそ1500フレームを超えると書き出しが止まるため、約20秒ずつ書き出してつなぐ。
    音声はつなぎ目でプツッとしないよう、最後に元の音声トラックをまるごと載せ直す。"""
    env = {**os.environ, "PRODUCER_BROWSER_GPU_MODE": os.environ.get("PRODUCER_BROWSER_GPU_MODE", "hardware")}
    outs = []
    for k, chunk in enumerate(split_parts(segs)):
        t0 = chunk[0]["at"]
        dur = round(sum(x["len"] for x in chunk), 4)
        hf = work / f"hf_part{k}"
        compose(p, [shifted(x, t0) for x in chunk], dur, base, audio, hf=hf, media_start=t0)
        out = work / f"part{k}.mp4"
        for attempt in range(4):
            r = subprocess.run([str(c) for c in [ad.HF_BIN, "render", hf, "-o", out, "--fps", FPS,
                                                  "-q", "draft" if draft else "delivery"]], env=env)
            if r.returncode == 0:
                break
            subprocess.run(["pkill", "-f", "chrome-headless-shell"])
            ad.log(f"パート{k + 1}の書き出しが止まったのでやり直します")
        else:
            sys.exit(f"パート{k + 1}の書き出しに失敗しました")
        ad.log(f"パート{k + 1} 完了（{t0:.1f}〜{t0 + dur:.1f}秒）")
        outs.append(out)
    (work / "parts.txt").write_text("".join(f"file '{o.name}'\n" for o in outs))
    raw = work / "render_raw.mp4"
    ad.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", work / "parts.txt", "-i", audio,
            "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", raw])
    return raw


def add_sfx(segs: list[dict], audio: Path, work: Path, cfg: dict) -> Path:
    """テロップの出に「ポン」、大きい数字に「キラッ」、寄りに「シュッ」、冒頭に「ドン」を重ねる。"""
    d = ad.STUDIO / "sfx"
    ev = []
    marked = cfg.get("mode") == "marked"  # marked：「ポン」は区間の pop（テロップ番号）に書いた所だけ＝起承転結の切り替わり・パワーワード
    for s in segs:
        sty = s.get("style", "normal")
        pops = set(s.get("pop", []))
        for k, part in enumerate(s["parts"]):
            t = part["start"]
            if marked and not (s["i"] == 0 and k == 0) and "#" not in part["text"]:
                if k in pops:
                    ev.append(("pop", t, cfg.get("pop", 0.45)))
                continue
            if s["i"] == 0 and k == 0:
                ev.append(("don", t, cfg.get("don", 0.55)))
            elif "#" in part["text"]:
                ev.append(("kira", t, cfg.get("kira", 0.35)))
            else:
                ev.append(("pop", t, cfg.get("pop", 0.45)))
        if "punch" in s and not (marked and (s["punch"] in pops or not s.get("whoosh", True))):
            pt = s["parts"][min(s["punch"], len(s["parts"]) - 1)]["start"]
            ev.append(("whoosh", max(0.0, pt - 0.12), cfg.get("whoosh", 0.4)))
        if sty in ("cta", "card") and not marked:
            ev.append(("pop", s["at"] + 0.05, cfg.get("pop", 0.45)))
    files = {"pop": d / "pa1.mp3", "kira": d / "kira2.mp3", "whoosh": d / "highspeed-movement1.mp3",
             "don": d / "don-1.mp3"}
    ins, fc, labels = ["-i", audio], "", ["[0:a]"]
    for n, (name, t, vol) in enumerate(ev):
        ins += ["-i", files[name]]
        tail = ",atrim=0:1.2" if name in ("don", "kira") else ""
        fc += f"[{n + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol}{tail},adelay={int(t * 1000)}:all=1[e{n}];"
        labels.append(f"[e{n}]")
    fc += "".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first[a]"
    out = work / "voice_sfx.m4a"
    ad.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[a]", "-c:a", "aac", "-b:a", "192k", out])
    ad.save_json(work / "sfx.json", ev)
    ad.log(f"効果音 {len(ev)} 個を入れました")
    return out


def cmd_talk(a) -> None:
    p = ad.Project(a.name)
    spec = ad.load_json(p.dir / "edit.json")
    bgs = spec.get("backgrounds") or {"main": {"file": spec["background"]}}
    keys = list(bgs) if a.bg == "all" else [a.bg or next(iter(bgs))]
    for key in keys:
        if a.variant:  # 冒頭違いなど：variants[名前] の区間で segments を差し替えた別バージョン
            v = spec["variants"][a.variant]
            ov, drop = v.get("segments", {}), set(v.get("drop", []))  # drop: 使わない区間の番号
            sp = {**spec, "segments": [{**seg, **ov[str(i)]} if str(i) in ov else seg
                                       for i, seg in enumerate(spec["segments"]) if i not in drop]}
            render_one(a, p, sp, key, bgs[key], tag=f"_{a.variant}")
        else:
            render_one(a, p, spec, key, bgs[key])


def render_one(a, p: ad.Project, spec: dict, key: str, bg: dict, tag: str = "") -> None:
    ad.log(f"背景 {key}: {bg['file']}" + (f"（{tag[1:]}）" if tag else ""))
    work = p.edit / f"talk_{key}{tag}"
    work.mkdir(parents=True, exist_ok=True)
    words_path = p.edit / "video_words_norm.json"
    if not words_path.exists():
        ad.save_json(words_path, ad.transcribe_whisper(p.dir / spec["video"], p.edit / "video_words.json"))
    words = ad.load_json(words_path)
    segs = build_segments(p, spec, work, bg)
    total = round(sum(s["len"] for s in segs), 4)
    n_sat = sum(1 for s in segs if s["who"] == "satsuei")
    ad.log(f"{len(segs)} 区間・{total:.1f} 秒（うち撮影者の余白 {n_sat} 区間・"
           f"{sum(s['len'] for s in segs if s['who'] == 'satsuei'):.1f} 秒）")
    (work / "list.txt").write_text("".join(f"file '{s['file'].name}'\n" for s in segs))
    joined = work / "joined.mp4"
    ad.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", work / "list.txt", "-c", "copy", joined])
    base = work / "base.mp4"
    # カットのディゾルブ：前の区間の続き（tail）を、次の区間の頭に重ねて xf コマで消していく。尺と音はそのまま
    tails = [(s["tail"], segs[k + 1]["at"]) for k, s in enumerate(segs) if s.get("tail")]
    vin, fc = ["-i", joined], "[0:v]null[m0];"
    for k, (tf, at) in enumerate(tails):
        n = ad.ffprobe_duration(tf)
        vin += ["-i", tf]
        fc += (f"[{k + 1}:v]format=yuva444p,fade=t=out:st=0:d={n:.4f}:alpha=1,setpts=PTS+{at:.4f}/TB[t{k}];"
               f"[m{k}][t{k}]overlay=eof_action=pass[m{k + 1}];")
    # 8GB 環境の書き出し安定のため、ベース映像は 1080×1920・30fps・標準色域に（ズーム時は少しだけ甘くなる）
    ad.run(["ffmpeg", "-y", "-v", "error", *vin, "-filter_complex",
            fc + f"[m{len(tails)}]fps={FPS},scale={W}:{H}:flags=lanczos:in_range=full:out_range=tv,format=yuv420p,"
            "tpad=stop_mode=clone:stop_duration=1[v]", "-map", "[v]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-g", str(FPS), "-keyint_min", str(FPS),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", base])
    audio = work / "voice.m4a"
    ad.run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-vn", "-c:a", "aac", "-b:a", "192k", audio])
    for s in segs:  # 別素材（追加撮影）の区間は、区間の音声だけを文字起こしして時刻を合わせる
        if s.get("video") and s["who"] == "nakamura":
            va, vb = s["v"]
            wj = work / f"words_{Path(s['video']).stem}_{va:.2f}.json"
            if not wj.exists():
                wav = work / f"words_{Path(s['video']).stem}_{va:.2f}.wav"
                # 短い区間（1秒前後）は whisper が落ちるため、前後 0.6 秒の余白込みで文字起こしし、区間内の単語だけ使う
                pa = max(0.0, va - 0.6)
                ad.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{pa:.3f}", "-to", f"{vb + 0.6:.3f}", "-i", p.dir / s["video"],
                        "-map", "0:a:0", "-ac", "1", "-ar", "16000", wav])
                ws = ad.transcribe_whisper(wav, wav.with_suffix(".whisper.json"))
                ad.save_json(wj, [{**w, "start": w["start"] + pa - va, "end": w["end"] + pa - va} for w in ws
                                  if va - 0.15 <= w["start"] + pa < vb])
            s["_words"] = [{**w, "start": w["start"] + va, "end": w["end"] + va} for w in ad.load_json(wj)]
    for s in segs:  # 撮影者の声の単語時刻（区間の元動画の時刻に換算）
        if s["who"] == "satsuei" and s.get("audio"):
            clip, _ = satsuei_clip(p, spec, s, work)
            wj = clip.with_suffix(".words.json")
            ws = ad.load_json(wj) if wj.exists() else ad.transcribe_whisper(clip, clip.with_suffix(".whisper.json"))
            ad.save_json(wj, ws)
            off = s["v"][0] + s["audio"].get("lead", 0.25)
            s["_words"] = [{**w, "start": w["start"] + off, "end": w["end"] + off} for w in ws]
    caption_parts(segs, words)
    ad.save_json(work / "timeline.json", [{k: (str(v) if isinstance(v, Path) else v) for k, v in s.items()} for s in segs])
    LOOK.clear()
    LOOK.update({k: spec[k] for k in ("look", "cta_color", "title", "title_dur", "notice") if k in spec})
    if spec.get("sfx"):  # テロップが出るたびの効果音を声のトラックに混ぜる（効果音ラボの素材）
        audio = add_sfx(segs, audio, work, spec["sfx"])
    compose(p, segs, total, base, audio)  # 全体版（プレビュー・テロップ一覧用）
    lint = subprocess.run([ad.HF_BIN, "lint", str(p.hf)], capture_output=True, text=True)
    print((lint.stdout or lint.stderr).strip().splitlines()[-1])
    raw = render_parts(p, segs, total, base, audio, work, a.draft)
    final = ad.loudnorm_to_output(p, raw, suffix=f"_{key}{tag}" + ("_draft" if a.draft else ""))
    p.set_state(rendered=str(final))
    ad.log(f"→ {final.relative_to(ad.STUDIO)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--bg", default="all")
    ap.add_argument("--variant", default="")
    cmd_talk(ap.parse_args())
