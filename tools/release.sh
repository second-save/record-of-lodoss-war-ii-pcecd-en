#!/bin/sh
# tools/release.sh VERSION: xdelta patches for the two data tracks (02 and its spare copy 11) + PATCHING.txt -> release/*.zip (run tools/build.py first)
set -eu
cd "$(dirname "$0")/.."
N='Record of Lodoss War II (Japan)'; ORIG="${ORIG:-../$N/$N}"; V="$1"; OUT="release/Record_of_Lodoss_War_II_PCECD_EN_v$V"
rm -rf "$OUT" "$OUT.zip"; mkdir -p "$OUT"
for t in 02 11; do
  xdelta3 -e -9 -f -B "$(stat -f %z "$ORIG/$N (Track $t).bin")" -s "$ORIG/$N (Track $t).bin" "build/disc/$N (Track $t).bin" "$OUT/track$t.xdelta"
done
{ cat docs/PATCHING.txt; echo; echo "Patched tracks (SHA-1):"; (cd build/disc && shasum "$N (Track 02).bin" "$N (Track 11).bin"); } > "$OUT/README.txt"
(cd release && zip -q -r "$(basename "$OUT").zip" "$(basename "$OUT")") && ls -la "$OUT" "$OUT.zip"
