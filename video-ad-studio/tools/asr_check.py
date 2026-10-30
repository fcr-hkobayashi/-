#!/usr/bin/env python3
"""2種類の文字起こし（ローカル Whisper と ElevenLabs Scribe）を照らし合わせ、食い違った所を拾う。

@MakeAI_CEO・@fujiryu00 のやり方：片方の文字起こしだけでは聞き違いに気づけないので、2つを比べて
数字・カタカナ・英字（固有名詞や金額）が食い違った所を優先して聞き直す。台本を渡すと、
2つの文字起こしが揃って台本と違う所（＝声のほうが読み違えている所）も出す。

使い方:
  python3 tools/asr_check.py <動画または音声> [--script 台本.txt] [--out 結果.md]
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ad  # noqa: E402  文字起こしの処理は ad.py と共通

KEY = re.compile(r"[0-9０-９一二三四五六七八九十百千万億円%％ァ-ヴーA-Za-zＡ-Ｚａ-ｚ]")
DIGIT = {c: i for i, c in enumerate("〇一二三四五六七八九")}
UNIT = {"十": 10, "百": 100, "千": 1000}
KANNUM = re.compile(r"(?:[0-9]+|[〇一二三四五六七八九十百千万億])+")


def kan2num(m: re.Match) -> str:
    """「五千三百四十」「5万」→「5340」「50000」。数字の書き方の違いを食い違いとして拾わないため"""
    total, chunk, cur = 0, 0, 0
    for c in re.findall(r"[0-9]+|.", m.group(0)):
        if c.isdigit() and c not in DIGIT:
            cur = int(c)
        elif c in DIGIT:
            cur = DIGIT[c]
        elif c in UNIT:
            chunk += (cur or 1) * UNIT[c]
            cur = 0
        else:  # 万・億
            total += (chunk + cur) * (10_000 if c == "万" else 100_000_000)
            chunk = cur = 0
    return str(total + chunk + cur)


def norm(text: str) -> str:
    text = KANNUM.sub(kan2num, unicodedata.normalize("NFKC", text))
    return "".join(c for c in text if c.isalnum() or KEY.match(c))


def chars(words: list[dict]) -> tuple[str, list[float]]:
    """単語列 → 正規化した文字列と、1文字ごとの開始時刻"""
    raw, rt = [], []
    for w in words:
        if w.get("type") == "event":
            continue
        t = unicodedata.normalize("NFKC", w["text"])
        raw.append(t)
        rt += [w["start"]] * len(t)
    raw = "".join(raw)  # 漢数字が単語をまたいで割れていても、つないでから変換する
    s, ts, i = [], [], 0
    for m in list(KANNUM.finditer(raw)) + [None]:
        end = m.start() if m else len(raw)
        for k in range(i, end):
            if raw[k].isalnum() or KEY.match(raw[k]):
                s.append(raw[k])
                ts.append(rt[k])
        if m:
            n = kan2num(m)
            s.append(n)
            ts += [rt[m.start()]] * len(n)
            i = m.end()
    return "".join(s), ts


def widen(s: str, i: int, j: int) -> tuple[int, int]:
    """食い違いが数字にかかっていたら、その数字全体まで広げる（「3」ではなく「5340」で見せる）"""
    touches = any(c.isdigit() for c in s[i:j]) or (i > 0 and s[i - 1].isdigit()) or (j < len(s) and s[j].isdigit())
    if touches:
        while i > 0 and s[i - 1].isdigit():
            i -= 1
        while j < len(s) and s[j].isdigit():
            j += 1
    return i, j


def diffs(a: str, b: str, ctx: int = 6):
    seen = set()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        i1, i2 = widen(a, i1, i2)
        j1, j2 = widen(b, j1, j2)
        if (i1, i2) in seen:
            continue
        seen.add((i1, i2))
        yield i1, i2, j1, j2, a[max(0, i1 - ctx):i1], a[i1:i2], b[j1:j2], a[i2:i2 + ctx]


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media", type=Path)
    ap.add_argument("--script", type=Path, help="台本（テキスト）。声の読み違いも調べる")
    ap.add_argument("--out", type=Path, help="結果を Markdown で保存する")
    a = ap.parse_args()
    if not ad.scribe_key_available():
        sys.exit("ElevenLabs のキーがありません（~/Developer/video-use/.env）。2種類で照合できません")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        ad.log("文字起こし 1/2: Whisper（このPC）")
        ww = ad.transcribe_whisper(a.media, tmp / "transcripts" / "w.whisper.json")
        ad.log("文字起こし 2/2: ElevenLabs Scribe")
        ws = ad.transcribe_scribe(a.media, tmp)
    sw, tw = chars(ww)
    ss, ts = chars(ws)

    rows = []
    for i1, i2, j1, j2, pre, x, y, post in diffs(ss, sw):
        if not (x or y):
            continue
        key = bool(KEY.search(x + y))
        rows.append((key, ts[min(i1, len(ts) - 1)] if ts else 0, pre, x or "（なし）", y or "（なし）", post))
    rows.sort(key=lambda r: (not r[0], r[1]))

    out = [f"# 文字起こしの照合: {a.media.name}", "",
           f"Scribe {len(ss)}字 / Whisper {len(sw)}字。食い違い {len(rows)}か所（★＝数字・カタカナ・英字を含む＝優先して聞き直す）", "",
           "| | 時刻 | 前後 | Scribe | Whisper |", "|---|---|---|---|---|"]
    out += [f"| {'★' if k else ''} | {mmss(t)} | {pre}…{post} | {x} | {y} |" for k, t, pre, x, y, post in rows]

    if a.script:
        sc = norm(a.script.read_text())
        both = []
        for i1, i2, j1, j2, pre, x, y, post in diffs(sc, ss):
            heard_w = y and y in sw  # Whisper も同じように聞いている＝声がそう言っている
            if KEY.search(x + y) and heard_w:
                both.append((pre, x or "（なし）", y, post))
        out += ["", f"## 台本と違う所（2つとも同じように聞いた＝声の読み違いの疑い）: {len(both)}か所", "",
                "| 前後 | 台本 | 聞こえた音 |", "|---|---|---|"]
        out += [f"| {pre}…{post} | {x} | {y} |" for pre, x, y, post in both]

    text = "\n".join(out) + "\n"
    if a.out:
        a.out.write_text(text)
        ad.log(f"保存: {a.out}")
    print(text)


if __name__ == "__main__":
    main()
