#!/bin/zsh
# HD-EPIC videos (mp4 only) for the given participants, from data.bris with plain curl; md5 checked against the
# official list (data/datasets/hd_epic/downloader_src/data/md5.txt; the downloader itself is not run). Resumable.
# Usage: scripts/hd_epic_fetch.sh P03 P04
cd "$(dirname "$0")/.."
B=https://data.bris.ac.uk/datasets/3cqb5b81wk2dc2379fx1mrxh47/
D=data/datasets/hd_epic
for P in "$@"; do
  grep "Videos/${P}/.*\.mp4$" ${D}/downloader_src/data/md5.txt | while read SUM F; do
    F=${F#./}; OUT=${D}/${F}; mkdir -p ${OUT:h}
    if [ -s ${OUT} ] && [ "$(md5 -q ${OUT})" = "${SUM}" ]; then echo "ok ${F}"; continue; fi
    curl -sSL -C - --retry 5 -o ${OUT} "${B}${F}" || { echo "FAILED ${F}"; continue; }
    [ "$(md5 -q ${OUT})" = "${SUM}" ] && echo "got ${F}" || echo "MD5 MISMATCH ${F}"
  done
done
echo "== done $(date)"
