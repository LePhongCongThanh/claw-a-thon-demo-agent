#!/bin/bash
# Render một hoặc nhiều file SVG nhân vật (220x300) thành PNG nền trong suốt 880x1200.
# Dùng: render_png.sh file1.svg [file2.svg ...]
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
[ -x "$CHROME" ] || { echo "Không tìm thấy Google Chrome tại $CHROME" >&2; exit 1; }
for f in "$@"; do
  abs="$(cd "$(dirname "$f")" && pwd)/$(basename "$f")"
  out="${abs%.svg}.png"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=4 \
    --window-size=220,300 --default-background-color=00000000 \
    --screenshot="$out" "file://$abs" >/dev/null 2>&1 && echo "$out"
done
