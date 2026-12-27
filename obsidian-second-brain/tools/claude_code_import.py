#!/usr/bin/env python3
"""Claude Code のセッション記録 (~/.claude/projects/**/*.jsonl) を Obsidian ノートに変換する。

claude.ai のブラウザ会話とは別に、Claude Code（CLI）のローカルセッション記録を取り込む。
1 セッション(.jsonl) = 1 Markdown ノートとして `40_Resources/ClaudeCode/` に書き出す。

使い方:
    # 既定: ~/.claude/projects 以下を全部（新規セッションのみ追加）
    python3 tools/claude_code_import.py

    # 既存ノートも“本物と同じ中身”に作り直す（初回アップグレード時はこれ）
    python3 tools/claude_code_import.py --overwrite

    # ツール出力も一切省略しない完全版（ノートが巨大になることあり）
    python3 tools/claude_code_import.py --overwrite --full

抽出方針（v2: 中身を全部残す）:
- 会話本文に加えて、Claude Code が実際に行った作業を時系列で残す:
    * ファイル編集 (Edit / MultiEdit) → 差分
    * ファイル作成 (Write)           → 内容
    * コマンド実行 (Bash)            → コマンド + 出力
    * 読み取り/検索 (Read/Grep/…)    → 対象 + 結果（既定は長い出力を省略）
    * 思考 (thinking)                → 折りたたみ表示
- システム注入（<system-reminder> 等）や環境メタは除外。
- ツールの「入力（＝実際にやった編集・コマンド）」は原則そのまま全文。
  ツールの「出力（＝結果ログ）」だけ既定で長さ上限を設ける（--full で解除）。
- セッション uuid で既存ファイルを判定。--overwrite で既存も作り直す。
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

INVALID = re.compile(r'[\\/:*?"<>|#\^\[\]]')
NOISE_PREFIXES = ("<system-reminder", "<command-", "Caveat:", "<local-command")

URL_RE = re.compile(r"https?://\S+")
# 先頭のリスト記号・引用符・空白
LEAD_RE = re.compile(r"^[\s*\-–—•>\u3000\[\]\(\)「」『』\"\']+")
# 本文と関係ないUIの決まり文句
CHATTER_RE = re.compile(
    r"(実行済み\s*\d+\s*件のコマンド"
    r"|使用済み\s*\d+\s*個のツール"
    r"|読み取り\s*\d+\s*個のファイル"
    r"|The user hasn't given a task yet"
    r"|Caveat:.*)",
    re.I,
)

# 既定の長さ上限（--full で無効化）
RESULT_CAP = 8000   # ツール出力（Bash の結果・Read の中身など）
INPUT_CAP = 40000   # ツール入力（Write の内容・巨大な編集など）の保険上限


def clean_title(text: str) -> str:
    """セッション冒頭の発言から、ファイル名・タイトルに使える短い日本語を作る。"""
    t = URL_RE.sub(" ", text or "")
    t = CHATTER_RE.sub(" ", t)
    t = re.sub(r"\s+", " ", t)
    t = LEAD_RE.sub("", t).strip()
    m = re.split(r"[。\n]|(?<=[a-z])\. ", t)
    first = (m[0] if m else t).strip()
    if len(first) >= 8:
        t = first
    return t[:60].strip()


def slugify(title: str, fallback: str) -> str:
    title = INVALID.sub("", (title or "").strip())
    title = re.sub(r"\s+", "_", title).strip("_")
    return title[:60] or fallback


def to_date(value: str) -> str:
    if not value:
        return ""
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return str(value)[:10]


def clip(text: str, cap: int) -> str:
    """cap>0 のとき、cap 文字で切り詰めて省略マークを付ける。"""
    text = text or ""
    if cap and len(text) > cap:
        return text[:cap] + f"\n…（さらに {len(text) - cap} 文字を省略）"
    return text


def rel(path: str, cwd: str) -> str:
    """cwd 配下なら相対パスに。見やすさのためだけ。"""
    if path and cwd and path.startswith(cwd):
        return path[len(cwd):].lstrip("/") or path
    return path or ""


def plain_text(content) -> str:
    """message.content からテキストブロックだけを連結（タイトル・ノイズ判定用）。"""
    if isinstance(content, str):
        return content.strip()
    parts = []
    for block in content or []:
        if isinstance(block, dict) and block.get("type") == "text" and isinstance(block.get("text"), str):
            parts.append(block["text"])
    return "\n\n".join(p.strip() for p in parts if p and p.strip())


def is_noise(text: str) -> bool:
    t = (text or "").lstrip()
    if not t:
        return True
    return t.startswith(NOISE_PREFIXES)


def result_to_text(content) -> str:
    """tool_result の content（str か block配列）を読めるテキストに。"""
    if isinstance(content, str):
        return content.strip()
    parts = []
    for block in content or []:
        if not isinstance(block, dict):
            if isinstance(block, str):
                parts.append(block)
            continue
        btype = block.get("type")
        if btype == "text" and isinstance(block.get("text"), str):
            parts.append(block["text"])
        elif btype == "image":
            parts.append("［画像］")
    return "\n".join(p for p in parts if p).strip()


def collect_results(records: list) -> dict:
    """tool_use_id -> {"text": ..., "is_error": bool} を集める。"""
    results = {}
    for o in records:
        msg = o.get("message")
        if not isinstance(msg, dict):
            continue
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                tid = block.get("tool_use_id")
                if tid:
                    results[tid] = {
                        "text": result_to_text(block.get("content")),
                        "is_error": bool(block.get("is_error")),
                    }
    return results


def parse_session(path: Path):
    """1 つの jsonl を読み、(meta, events) を返す。

    events は時系列の作業ログ:
      ("user", text)
      ("assistant", text)
      ("thinking", text)
      ("tool", {name, input, result, is_error})
    """
    records = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    results = collect_results(records)
    meta = {"session_id": path.stem, "cwd": "", "git_branch": "", "first": "", "last": ""}
    events = []

    for o in records:
        if o.get("type") not in ("user", "assistant"):
            continue
        msg = o.get("message")
        if not isinstance(msg, dict):
            continue
        role = msg.get("role")
        ts = to_date(o.get("timestamp"))
        if ts:
            meta["first"] = meta["first"] or ts
            meta["last"] = ts
        meta["cwd"] = meta["cwd"] or o.get("cwd", "")
        meta["git_branch"] = meta["git_branch"] or o.get("gitBranch", "")

        content = msg.get("content")
        if isinstance(content, str):
            text = content.strip()
            if text and not (role == "user" and is_noise(text)):
                events.append((role, text))
            continue

        for block in content or []:
            if not isinstance(block, dict):
                continue
            btype = block.get("type")
            if btype == "text":
                text = (block.get("text") or "").strip()
                if text and not (role == "user" and is_noise(text)):
                    events.append((role, text))
            elif btype == "thinking":
                think = (block.get("thinking") or "").strip()
                if think:
                    events.append(("thinking", think))
            elif btype == "tool_use":
                res = results.get(block.get("id"), {})
                events.append(("tool", {
                    "name": block.get("name") or "tool",
                    "input": block.get("input") or {},
                    "result": res.get("text", ""),
                    "is_error": res.get("is_error", False),
                }))
            # tool_result は上の collect_results で処理済み
    return meta, events


def render_tool(ev: dict, cwd: str, result_cap: int, input_cap: int) -> list:
    """1 つのツール呼び出しを読めるブロックにする。"""
    name = ev["name"]
    inp = ev["input"] if isinstance(ev["input"], dict) else {}
    result = ev["result"]
    err = " ⚠️エラー" if ev["is_error"] else ""
    out = []

    def add_result(cap=result_cap, lang=""):
        if result:
            out.append("出力:")
            out.append(f"```{lang}")
            out.append(clip(result, cap))
            out.append("```")

    if name in ("Edit", "MultiEdit"):
        fp = rel(inp.get("file_path", ""), cwd)
        out.append(f"**🔧 {name}**{err} `{fp}`")
        edits = inp.get("edits") or [{"old_string": inp.get("old_string", ""),
                                      "new_string": inp.get("new_string", "")}]
        for e in edits:
            old = clip(e.get("old_string", ""), input_cap)
            new = clip(e.get("new_string", ""), input_cap)
            out.append("```diff")
            out += [f"- {ln}" for ln in old.splitlines()] or ["- "]
            out += [f"+ {ln}" for ln in new.splitlines()] or ["+ "]
            out.append("```")

    elif name == "Write":
        fp = rel(inp.get("file_path", ""), cwd)
        out.append(f"**🔧 Write**{err} `{fp}`")
        out.append("```")
        out.append(clip(inp.get("content", ""), input_cap))
        out.append("```")

    elif name == "Bash":
        desc = inp.get("description", "")
        out.append(f"**🔧 Bash**{err}" + (f" — {desc}" if desc else ""))
        out.append("```bash")
        out.append(clip(inp.get("command", ""), input_cap))
        out.append("```")
        add_result()

    elif name == "Read":
        fp = rel(inp.get("file_path", ""), cwd)
        rng = ""
        if inp.get("offset") or inp.get("limit"):
            rng = f" (offset {inp.get('offset','')}, limit {inp.get('limit','')})"
        out.append(f"**🔧 Read**{err} `{fp}`{rng}")
        add_result()

    elif name in ("Grep", "Glob"):
        q = inp.get("pattern", inp.get("query", ""))
        where = rel(inp.get("path", ""), cwd)
        out.append(f"**🔧 {name}**{err} `{q}`" + (f" in `{where}`" if where else ""))
        add_result()

    elif name == "TodoWrite":
        out.append(f"**🔧 TodoWrite**{err}")
        todos = inp.get("todos") or []
        for t in todos:
            mark = {"completed": "x", "in_progress": "~"}.get(t.get("status", ""), " ")
            out.append(f"- [{mark}] {t.get('content', t.get('activeForm',''))}")

    else:
        out.append(f"**🔧 {name}**{err}")
        try:
            pretty = json.dumps(inp, ensure_ascii=False, indent=2)
        except (TypeError, ValueError):
            pretty = str(inp)
        if pretty and pretty not in ("{}", "null"):
            out.append("```json")
            out.append(clip(pretty, input_cap))
            out.append("```")
        add_result()

    out.append("")
    return out


def render(meta: dict, events: list, result_cap: int, input_cap: int,
           include_thinking: bool) -> tuple:
    first_user = next((t for r, t in events if r == "user"), "") or ""
    title = clean_title(first_user) or "Claude Codeセッション"
    created = meta["first"] or "0000-00-00"
    fname = f"{created}-{slugify(title, meta['session_id'][:8])}.md"

    n_tools = sum(1 for r, _ in events if r == "tool")
    lines = [
        "---",
        f'title: "{title.replace(chr(34), chr(39))}"',
        f"created: {created}",
        f"updated: {meta['last'] or created}",
        f"session_id: {meta['session_id']}",
        "tags: [claude-code, resource]",
        "type: resource",
        "status: active",
        "source: claude-code",
        f'cwd: "{meta["cwd"]}"',
        f"git_branch: {meta['git_branch']}",
        "---",
        "",
        f"# {title}",
        "",
        f"> Claude Code セッション完全記録（{created} 〜 {meta['last'] or created}）"
        f" / 会話 + ツール実行 {n_tools} 件（編集・コマンド・出力を含む）。",
        "",
    ]
    for role, payload in events:
        if role == "user":
            lines += ["### 🧑 あなた", "", payload, ""]
        elif role == "assistant":
            lines += ["### 🤖 Claude", "", payload, ""]
        elif role == "thinking":
            if include_thinking:
                lines += ["<details><summary>💭 思考</summary>", "",
                          payload, "", "</details>", ""]
        elif role == "tool":
            lines += render_tool(payload, meta["cwd"], result_cap, input_cap)
    return fname, "\n".join(lines), title


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default=str(Path.home() / ".claude" / "projects"),
                    help="jsonl ファイル or ディレクトリ（既定 ~/.claude/projects）")
    ap.add_argument("--out", default="40_Resources/ClaudeCode", help="出力フォルダ")
    ap.add_argument("--overwrite", action="store_true",
                    help="既存セッションのノートも作り直す（初回アップグレード用）")
    ap.add_argument("--full", action="store_true",
                    help="ツール出力の長さ上限を外して完全に残す")
    ap.add_argument("--no-thinking", action="store_true", help="思考ブロックを含めない")
    ap.add_argument("--max-result-chars", type=int, default=RESULT_CAP,
                    help=f"ツール出力の最大文字数（既定 {RESULT_CAP}、0 で無制限）")
    args = ap.parse_args()

    result_cap = 0 if args.full else args.max_result_chars
    input_cap = 0 if args.full else INPUT_CAP

    src = Path(args.input).expanduser()
    if src.is_dir():
        files = sorted(src.rglob("*.jsonl"))
    elif src.is_file():
        files = [src]
    else:
        print(f"[error] 入力が見つかりません: {src}", file=sys.stderr)
        return 1
    if not files:
        print(f"[warn] jsonl が見つかりません: {src}")
        return 0

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # 既存ノートを session_id で索引（タイトル規則を変えても二重取り込みしない）。
    existing = {}
    for md in out.glob("*.md"):
        head = md.read_text(encoding="utf-8", errors="ignore")[:600]
        m = re.search(r"(?m)^session_id: (\S+)", head)
        if m:
            existing[m.group(1)] = md

    written = updated = skipped = empty = 0
    index = []
    for path in files:
        meta, events = parse_session(path)
        if not events:
            empty += 1
            continue
        fname, body, title = render(meta, events, result_cap, input_cap,
                                    include_thinking=not args.no_thinking)
        prev = existing.get(meta["session_id"])
        if prev:
            # 既存。--overwrite のときだけ、同じファイル名のまま中身を更新する。
            if args.overwrite:
                prev.write_text(body, encoding="utf-8")
                updated += 1
            else:
                skipped += 1
            index.append((meta["first"], title, prev.name))
            continue
        dest = out / fname
        if dest.exists():
            skipped += 1
            index.append((meta["first"], title, fname))
            continue
        dest.write_text(body, encoding="utf-8")
        existing[meta["session_id"]] = dest
        written += 1
        index.append((meta["first"], title, fname))

    index.sort(reverse=True)
    idx = ["---", "title: ClaudeCode索引", "tags: [claude-code, index, meta]",
           "type: resource", "---", "", "# Claude Code セッション索引", "",
           f"取り込み {len(index)} 件（新規 {written} / 更新 {updated} / 既存 {skipped} / 本文なし {empty}）。"
           f"最終更新 {datetime.now().strftime('%Y-%m-%d')}", ""]
    for created, title, fname in index:
        idx.append(f"- {created or '----'} [[{fname[:-3]}|{title}]]")
    (out / "_ClaudeCode索引.md").write_text("\n".join(idx) + "\n", encoding="utf-8")

    print(f"[done] 新規 {written} / 更新 {updated} / スキップ {skipped} / 本文なし {empty} → {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
