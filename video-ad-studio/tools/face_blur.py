# /// script
# requires-python = ">=3.10"
# dependencies = ["opencv-python-headless>=4.9,<5", "numpy"]
# ///
"""動画の中の顔を自動で追いかけてぼかす（@fujiryu00 の「顔のぼかしは OpenCV の追跡」）。

映り込んだ他人の顔、出演者の同意が取れていない顔、顔なしアカウントの素材に使う。
検出は OpenCV 公式の顔検出モデル YuNet（tools/models/、横顔・小さい顔・文字の誤検出に強い）。
取りこぼしでぼかしが一瞬外れないよう、
最後に見つけた位置を数コマ持ち越し、枠は少し広げてなめらかに動かす。音声はそのまま残す。

使い方:
  uv run tools/face_blur.py <入力.mp4> [-o 出力.mp4] [--mode blur|pixelate] [--pad 0.35] [--hold 8]
書き出したら、必ずコマを目で見て、ぼかしが外れているコマが無いかを確かめる（look.py など）。
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np


MODEL = Path(__file__).parent / "models/face_detection_yunet_2023mar.onnx"  # opencv_zoo（MIT）


def detect(frame: np.ndarray, det) -> list[tuple[int, int, int, int]]:
    _, faces = det.detect(frame)
    return [] if faces is None else [tuple(int(v) for v in f[:4]) for f in faces]


def iou(a, b) -> float:
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    ix, iy = max(0, min(ax2, bx2) - max(a[0], b[0])), max(0, min(ay2, by2) - max(a[1], b[1]))
    inter = ix * iy
    return inter / float(a[2] * a[3] + b[2] * b[3] - inter or 1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    ap.add_argument("--mode", choices=["blur", "pixelate"], default="blur")
    ap.add_argument("--pad", type=float, default=0.35, help="枠を顔の大きさの何割広げるか")
    ap.add_argument("--hold", type=int, default=8, help="見失ってから何コマぼかしを残すか")
    ap.add_argument("--confirm", type=int, default=2, help="何コマ続けて見つかったら顔とみなすか")
    ap.add_argument("--score", type=float, default=0.6, help="顔とみなす確からしさ（下げると取りこぼしが減り、誤検出が増える）")
    a = ap.parse_args()
    out = a.out or a.src.with_name(a.src.stem + "_faceblur.mp4")
    if out.exists():
        raise SystemExit(f"出力先が既にあります: {out}")

    cap = cv2.VideoCapture(str(a.src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    det = cv2.FaceDetectorYN.create(str(MODEL), "", (W, H), a.score, 0.3, 50)
    tracks: list[dict] = []  # {"box": (x,y,w,h), "miss": 見失ったコマ数, "hits": 見つけたコマ数}
    hit_frames = n = 0
    with tempfile.TemporaryDirectory() as tmp:
        silent = Path(tmp) / "v.mp4"
        wr = cv2.VideoWriter(str(silent), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            n += 1
            found = detect(frame, det)
            for t in tracks:
                t["miss"] += 1
            for b in found:
                best = max(tracks, key=lambda t: iou(t["box"], b), default=None)
                if best is not None and iou(best["box"], b) > 0.2:
                    best["box"] = tuple(int(0.6 * nb + 0.4 * ob) for nb, ob in zip(b, best["box"]))  # なめらかに追う
                    best["miss"] = 0
                    best["hits"] += 1
                else:
                    tracks.append({"box": b, "miss": 0, "hits": 1})
            # 一瞬だけの検出（字幕の文字などの誤検出）は捨てる。続けて見つかった顔だけをぼかす
            tracks = [t for t in tracks if t["miss"] <= (a.hold if t["hits"] >= a.confirm else 1)]
            shown = [t for t in tracks if t["hits"] >= a.confirm]
            hit_frames += bool(shown)
            for t in shown:
                x, y, w, h = t["box"]
                px, py = int(w * a.pad), int(h * a.pad)
                x0, y0, x1, y1 = max(0, x - px), max(0, y - py), min(W, x + w + px), min(H, y + h + py)
                roi = frame[y0:y1, x0:x1]
                if roi.size == 0:
                    continue
                if a.mode == "pixelate":
                    small = cv2.resize(roi, (max(1, (x1 - x0) // 16), max(1, (y1 - y0) // 16)))
                    frame[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
                else:
                    k = max(31, ((x1 - x0) // 3) | 1)
                    frame[y0:y1, x0:x1] = cv2.GaussianBlur(roi, (k, k), 0)
            wr.write(frame)
        wr.release()
        cap.release()
        # 映像はぼかした版、音声は元のまま
        subprocess.run([shutil.which("ffmpeg") or "ffmpeg", "-v", "error", "-i", str(silent), "-i", str(a.src),
                        "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "copy", str(out)], check=True)
    print(f"{out}  （顔をぼかしたコマ {hit_frames}/{n}）")


if __name__ == "__main__":
    main()
