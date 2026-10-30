#!/bin/bash
# nakamura-cr01 の1本を、書き出し→1.25倍速→効果音→BGM→共有用(720px)まで一気に作る。
#   使い方: bash tools/ugc_pipe.sh <バリアント名の「冒頭」より後ろ> <版タグ>
#   例:     bash tools/ugc_pipe.sh 2 v57        （冒頭2 を v57 として）
#           bash tools/ugc_pipe.sh 1_参考 r1    （「冒頭1_参考」を r1 として）
set -e
cd "$(dirname "$0")/.."
V=$1; TAG=$2; P=projects/nakamura-cr01/output; N=nakamura-cr01_冒頭$V
python3 tools/ugc.py nakamura-cr01 --variant 冒頭$V 2>&1 | tail -1
RAW=$(ls -t $P/${N}_*s.mp4 | grep -E "${N}_[0-9]+s.mp4$" | head -1)
ffmpeg -y -v error -i "$RAW" -filter_complex "[0:v]setpts=PTS/1.25,fps=30[v];[0:a]atempo=1.25[a]" -map "[v]" -map "[a]" \
  -c:v libx264 -preset fast -crf 17 -c:a aac -b:a 192k $P/${N}_x125_g.mp4
python3 tools/sfx_mix.py nakamura-cr01 ${N}_x125_g.mp4 --variant 冒頭$V --suffix _sfx >/dev/null
rm -f $P/${N}_BGM_${TAG}_*.mp4
python3 tools/bgm.py nakamura-cr01 ${N}_x125_g_sfx.mp4 assets/bgm/white_philosophy.mp3 --suffix _冒頭${V}_BGM_$TAG \
  --target -21 --duck-ratio 2.2 --xfade 1.5 2>&1 | tail -1
F=$(ls $P/*冒頭${V}_BGM_${TAG}*.mp4 | head -1)
ffmpeg -y -v error -i "$F" -vf scale=720:-2 -c:v libx264 -crf 24 -preset medium -c:a aac -b:a 128k $P/Cr1冒頭${V}_${TAG}_共有用.mp4
echo done $F
