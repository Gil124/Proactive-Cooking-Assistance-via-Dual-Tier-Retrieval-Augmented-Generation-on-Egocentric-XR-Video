#!/bin/zsh
# HD-EPIC dev videos re-encoded small for K2 (448 × 448, 4 fps, no audio; hardware encoder), after the download.
# data/datasets/hd_epic/small/<video_id>.mp4. Usage: scripts/hd_epic_small.sh P03 P04
cd "$(dirname "$0")/.."
while pgrep -f "hd_epic_fetch\.sh" > /dev/null; do sleep 60; done
D=data/datasets/hd_epic; mkdir -p ${D}/small
for P in "$@"; do
  for F in ${D}/Videos/${P}/*.mp4; do
    O=${D}/small/${F:t}
    [ -s ${O} ] && continue
    ffmpeg -v error -y -i ${F} -an -vf "fps=4,scale=448:448" -c:v h264_videotoolbox -b:v 900k ${O}.tmp.mp4 && mv ${O}.tmp.mp4 ${O} \
      && echo "small ${F:t}" || echo "FAILED ${F:t}"
  done
done
echo "== done $(date)"
