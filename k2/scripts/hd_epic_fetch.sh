#!/bin/zsh
# HD-EPIC videos (mp4 only) for the given participants, from data.bris with plain curl, 6 files in parallel (the server
# caps each connection at about 3 MB/s); md5 checked against the official list
# (data/datasets/hd_epic/downloader_src/data/md5.txt; the downloader itself is not run). Resumable.
# Usage: scripts/hd_epic_fetch.sh P03 P04
cd "$(dirname "$0")/.."
export B=https://data.bris.ac.uk/datasets/3cqb5b81wk2dc2379fx1mrxh47/
export D=data/datasets/hd_epic
one() {
  SUM=$1; F=${2#./}; OUT=${D}/${F}; mkdir -p ${OUT:h}
  if [ -s ${OUT} ] && [ "$(md5 -q ${OUT})" = "${SUM}" ]; then echo "ok ${F}"; return; fi
  curl -sSL -C - --retry 5 -o ${OUT} "${B}${F}" || { echo "FAILED ${F}"; return; }
  [ "$(md5 -q ${OUT})" = "${SUM}" ] && echo "got ${F}" || echo "MD5 MISMATCH ${F}"
}
for P in "$@"; do
  grep "Videos/${P}/.*\.mp4$" ${D}/downloader_src/data/md5.txt
done | while read SUM F; do
  while [ $(jobs -r | wc -l) -ge 6 ]; do sleep 2; done
  one ${SUM} ${F} &
done
wait
echo "== done $(date)"
