#!/usr/bin/env python3
"""台本DB（スプレッドシート）から型1（ナレーション＋Bロール）の広告を一括で書き出す。

  ad batch new   <campaign>   batches/<campaign>/ にひな形（batch.json・hooks.csv・bodies.csv）を作る
  ad batch check <campaign>   書き出さずに検査（Bロールの有無・NG表現・1行の文字数）と広告ID一覧
  ad batch build <campaign> [--only C01_H1,C02_H1] [--draft]
                              1広告ずつ ad story で書き出し → output/<ID>_<秒>s_v<版>.mp4 と確認用シート

台本DB は「フック × 本編」に分けて持つ（Meta Andromeda 対策：見た目の差ではなく訴求コンセプトで分ける）。
  bodies.csv … コンセプトごとの本編。1行＝1カット（コンセプト / 種類 / ラベル / テロップ / 読み / Bロール / CTA）
  hooks.csv  … 広告ごとの冒頭。1行＝1カット（広告ID / コンセプト / テロップ / 読み / Bロール / 状態）
               同じ広告IDの行を続けると冒頭が複数カットになる。状態が「保留」の広告は書き出さない
  広告 C01_H2 ＝ hooks.csv の C01_H2 の行 ＋ bodies.csv の C01 の行
テロップ記法は story と同じ（/ で改行、*語* で黄色、!語! で赤）。種類は 空欄=通常 / hook / card / cta。
"""
from __future__ import annotations

import argparse
import csv
import re
import shutil
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ad  # noqa: E402
import story  # noqa: E402

BATCHES = ad.STUDIO / "batches"
MAX_LINE = 14  # 1行の目安（全角換算）。超えると story.fit で文字が小さくなる

HOOK_COLS = ["広告ID", "コンセプト", "テロップ", "読み", "Bロール", "状態"]
BODY_COLS = ["コンセプト", "コンセプト名", "種類", "ラベル", "テロップ", "読み", "Bロール", "CTA"]


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def write_csv(path: Path, cols: list[str], rows: list[list[str]]) -> None:
    # BOM 付き UTF-8：Excel・Google スプレッドシートのどちらで開いても文字化けしない
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)


class Campaign:
    def __init__(self, name: str):
        self.dir = BATCHES / name
        if not self.dir.exists():
            sys.exit(f"キャンペーンがありません: {self.dir}（ad batch new {name} で作成）")
        self.conf = ad.load_json(self.dir / "batch.json", {})
        self.broll = (self.dir / self.conf.get("broll_dir", "broll")).resolve()
        self.hooks = read_csv(self.dir / "hooks.csv")
        self.bodies = read_csv(self.dir / "bodies.csv")

    def ads(self) -> dict[str, dict]:
        """広告ID → {concept, hook: [行], body: [行], hold}（出現順）"""
        out: dict[str, dict] = {}
        for r in self.hooks:
            if not r.get("広告ID"):
                continue
            a = out.setdefault(r["広告ID"], {"concept": r["コンセプト"], "hook": [], "hold": False})
            a["hook"].append(r)
            a["hold"] |= r.get("状態") == "保留"
        for a in out.values():
            a["body"] = [r for r in self.bodies if r["コンセプト"] == a["concept"]]
            a["name"] = next((r["コンセプト名"] for r in a["body"] if r.get("コンセプト名")), "")
        return out


def to_shot(r: dict, default_style: str = "") -> dict:
    s = {"telop": r["テロップ"]}
    style = r.get("種類") or default_style
    if style:
        s["style"] = style
    for col, key in (("読み", "read"), ("Bロール", "broll"), ("ラベル", "label"), ("CTA", "cta")):
        if r.get(col):
            s[key] = r[col]
    return s


def check(c: Campaign) -> list[str]:
    """問題の一覧（空なら書き出してよい）。"""
    problems, ng = [], c.conf.get("ng_expressions", [])
    have = {p.stem for p in c.broll.glob("*")} if c.broll.exists() else set()
    if not c.broll.exists():
        problems.append(f"Bロールのフォルダがありません: {c.broll}")
    ads = c.ads()
    for aid, a in ads.items():
        if not re.fullmatch(r"C\d{2}_H\d+", aid):
            problems.append(f"{aid}: 広告IDは C01_H1 の形にしてください")
        if not a["body"]:
            problems.append(f"{aid}: bodies.csv にコンセプト {a['concept']} の本編がありません")
        if not any((r.get("種類") == "cta") for r in a["body"]):
            problems.append(f"{aid}: 本編に CTA（種類=cta）の行がありません")
        for r in a["hook"] + a["body"]:
            where = f"{aid}「{story.plain(r['テロップ'])[:16]}」"
            if r.get("Bロール") and r["Bロール"] not in have:
                problems.append(f"{where}: Bロール {r['Bロール']} が {c.broll.name}/ にありません")
            if not r.get("Bロール") and (r.get("種類") or "") != "card":
                problems.append(f"{where}: Bロールが空です（黒画面にするなら種類を card に）")
            for ln in r["テロップ"].split("/"):
                if story.visible_len(ln) > MAX_LINE:
                    problems.append(f"{where}: 1行 {story.visible_len(ln):.0f} 字（目安 {MAX_LINE} 字以内。/ で改行）")
            text = story.plain(r["テロップ"] + r.get("CTA", "")) + r.get("読み", "")
            for x in ng:
                for m in re.finditer(x["pattern"], text):
                    problems.append(f"{where}: 「{m.group(0)}」{x['reason']}")
    # 本編のコンセプトが重複していないか（同じ本編の色違いを量産しない）
    if len({a["concept"] for a in ads.values()}) < 2 and len(ads) > 3:
        problems.append("コンセプトが1種類しかありません。Andromeda では同じ広告とみなされやすいので、訴求の違う本編を足してください")
    # 同じ広告IDで重複は一度だけ報告
    return list(dict.fromkeys(problems))


def contact_sheet(video: Path, out: Path) -> None:
    """1秒ごとのコマを並べた確認用シート（赤枠＝セーフゾーン）。"""
    sz = ad.brand()["safe_zone"]
    box = (f"drawbox=x={sz['left']}:y={sz['top']}:w={ad.W - sz['left'] - sz['right']}:"
           f"h={ad.H - sz['top'] - sz['bottom']}:color=red@0.9:t=6")
    n = int(ad.ffprobe_duration(video)) + 1
    cols = 8
    ad.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf",
            f"fps=1,{box},scale=216:384,tile={cols}x{(n + cols - 1) // cols}:padding=4:color=white",
            "-frames:v", "1", out])


def cmd_batch(a) -> None:
    if a.action == "new":
        d = BATCHES / a.campaign
        if d.exists():
            sys.exit(f"もうあります: {d}")
        (d / "broll").mkdir(parents=True)
        ad.save_json(d / "batch.json", {
            "title": a.campaign, "version": 1, "voice": "Kyoko", "rate": 300,
            "disclaimer": "※成果を保証するものではありません\n※映像はイメージです",
            "broll_dir": "broll", "bgm": None,
            "ng_expressions": [{"pattern": "誰でも|簡単に?|必ず|絶対|確実|保証します|楽して|不労所得",
                                "reason": "誇大・断定表現（景品表示法）。言い換える"}]})
        write_csv(d / "hooks.csv", HOOK_COLS, [["C01_H1", "C01", "フックの文言/*強調*", "", "L01", ""]])
        write_csv(d / "bodies.csv", BODY_COLS, [
            ["C01", "損失回避", "", "", "本編の1カット目", "", "L02", ""],
            ["C01", "", "cta", "", "まずは話すだけでOK", "", "L03", "画面下のリンクから/*LINEで無料相談*"]])
        ad.log(f"作成: {d.relative_to(ad.STUDIO)}（broll/ に素材、hooks.csv・bodies.csv に台本）")
        return

    c = Campaign(a.campaign)
    ads = c.ads()
    problems = check(c)
    ad.log(f"広告 {len(ads)} 本（コンセプト {len({x['concept'] for x in ads.values()})} 種）")
    for aid, x in ads.items():
        print(f"  {aid}  {x['name'] or x['concept']}  {'[保留] ' if x['hold'] else ''}"
              f"{story.plain(x['hook'][0]['テロップ'])}（本編 {len(x['body'])} カット）")
    if problems:
        print("\n".join(["", "要確認:"] + [f"  - {p}" for p in problems]))
    if a.action == "check":
        return
    if problems:
        sys.exit("要確認の項目を直してから build してください")

    want = set(a.only.split(",")) if a.only else None
    targets = [aid for aid, x in ads.items() if not x["hold"] and (want is None or aid in want)]
    if want and (missing := want - set(ads)):
        sys.exit(f"広告IDがありません: {', '.join(sorted(missing))}")
    out_dir = c.dir / "output"
    out_dir.mkdir(exist_ok=True)
    ver = c.conf.get("version", 1)
    for i, aid in enumerate(targets, 1):
        x = ads[aid]
        ad.log(f"[{i}/{len(targets)}] {aid} を書き出し")
        work = c.dir / "work" / aid
        work.mkdir(parents=True, exist_ok=True)
        ad.save_json(work / "shots.json", {
            "title": f"{c.conf.get('title', a.campaign)} {aid}",
            "disclaimer": c.conf.get("disclaimer", ""), "voice": c.conf.get("voice", "Kyoko"),
            "rate": c.conf.get("rate", 300),
            "shots": [to_shot(r, "hook") for r in x["hook"]] + [to_shot(r) for r in x["body"]]})
        # Bロール・本番ナレーション（narration/<ID>/shot_01.wav …）・BGM はリンクで渡す
        links = {"broll": c.broll, "narration": c.dir / "narration" / aid}
        if c.conf.get("bgm"):
            bgm = (c.dir / c.conf["bgm"]).resolve()
            links[f"bgm{bgm.suffix}"] = bgm
        for name, src in links.items():
            dst = work / name
            if dst.is_symlink() or dst.exists():
                dst.unlink() if dst.is_symlink() else shutil.rmtree(dst)
            if src.exists():
                dst.symlink_to(src)
        story.cmd_story(argparse.Namespace(name=str(work), draft=a.draft))
        rendered = Path(ad.Project(str(work)).state["rendered"])
        secs = int(round(ad.ffprobe_duration(rendered)))
        final = out_dir / f"{aid}_{secs}s_v{ver}{'_draft' if a.draft else ''}.mp4"
        shutil.copy2(rendered, final)
        contact_sheet(final, final.with_suffix(".png"))

    # 一覧（広告名＝ファイル名にそろえて入稿すると、Meta の成果をコンセプト・フック単位で集計できる）
    # --only で分けて書き出しても、output/ にある同じ版の広告はすべて載せる
    results = []
    for aid, x in ads.items():
        for f in sorted(out_dir.glob(f"{aid}_*s_v{ver}{'_draft' if a.draft else ''}.mp4")):
            results.append((aid, x, int(f.stem.split("_")[2].rstrip("s")), f))
    idx = out_dir / "index.md"
    lines = [f"# {c.conf.get('title', a.campaign)} 書き出し一覧（{date.today()}・v{ver}）", "",
             "| 広告名（＝ファイル名） | コンセプト | フック | 尺 |", "|---|---|---|---|"]
    lines += [f"| {f.stem} | {x['concept']} {x['name']} | {story.plain(x['hook'][0]['テロップ'])} | {s}秒 |"
              for _, x, s, f in results]
    lines += ["", "- 確認用シート（1秒ごと・赤枠＝セーフゾーン）は同名の .png",
              "- 入稿前に人が目視QA（誤字・はみ出し・音量・表現）。ナレーションが仮の合成音声の場合は差し替えてから入稿"]
    idx.write_text("\n".join(lines) + "\n", encoding="utf-8")
    ad.log(f"完了 {len(targets)} 本（一覧には {len(results)} 本）→ {out_dir.relative_to(ad.STUDIO)}/（一覧: index.md）")
