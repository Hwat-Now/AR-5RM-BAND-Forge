#!/usr/bin/env bash
# Builds all 30 screen designs, with custom bands, for the AR-5RM and YP07.
# Needs Rust with the thumbv7em-none-eabi target (the upstream project uses 1.99.1) and Python 3.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; P="$ROOT/source/UV-5RM Custom Firmware"
TOOLCHAIN="${TOOLCHAIN:-1.99.1}"
UIS=$(cd "$P/source-changes" && python3 -c "import re;s=open('build_uis.py').read();d=s[s.index('OWN = {'):s.index('# The home screens in src/ui/looks/faces, Pebble')];print(' '.join(re.findall(r'\"(\w+)\": \"',d)))")
for hw in ar5rm-nrf-bench-full-power:AR-5RM yp07:YP07; do
  feat=${hw%:*}; label=${hw#*:}; mkdir -p "$ROOT/build/$label"
  for u in $UIS; do
    f=$feat; name=RETICLE
    if [ "$u" != current ]; then f=$feat,ui-$u; name=$(echo "$u" | tr a-z A-Z); fi
    (cd "$P/firmware-source" && cargo "+$TOOLCHAIN" build --release --features "$f" --target-dir "$ROOT/build/target-$label")
    python3 "$P/source-changes/elf2bin.py" "$ROOT/build/target-$label/thumbv7em-none-eabi/release/bf5rh-fw" "$ROOT/build/fw.bin"
    python3 - "$P/source-changes" "$ROOT/build/fw.bin" "$ROOT/build/$label/${label}_BANDS_${name}.BF" <<'PY'
import sys; sys.path.insert(0, sys.argv[1]); import wrap_bf
open(sys.argv[3], 'wb').write(wrap_bf.wrap(open(sys.argv[2], 'rb').read()))
PY
  done
done
