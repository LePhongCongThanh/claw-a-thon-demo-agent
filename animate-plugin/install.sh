#!/bin/bash
# Cài plugin Chibi Character vào Adobe Animate trên macOS.
#   ./install.sh          cài lệnh menu Commands (không cần đổi cài đặt bảo mật nào)
#   ./install.sh --panel  cài thêm panel HTML (CEP) vào ~/Library/Application Support/Adobe/CEP/extensions
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ADOBE="$HOME/Library/Application Support/Adobe"

found=0
for cfg in "$ADOBE"/Animate*/*/Configuration; do
  [ -d "$cfg" ] || continue
  found=1
  mkdir -p "$cfg/Commands"
  rm -rf "$cfg/Commands/ChibiCharacter"
  cp -R "$HERE/ChibiCharacter" "$cfg/Commands/"
  cp "$HERE/Commands/"*.jsfl "$cfg/Commands/"
  echo "Đã cài lệnh vào: $cfg/Commands"
done
if [ "$found" = 0 ]; then
  echo "Không tìm thấy thư mục cấu hình Animate trong $ADOBE."
  echo "Hãy mở Animate ít nhất một lần, hoặc chép thủ công thư mục ChibiCharacter và các file Commands/*.jsfl"
  echo "vào <Configuration>/Commands (trong Animate: Window > Output, chạy fl.trace(fl.configURI) để biết đường dẫn)."
fi

if [ "$1" = "--panel" ]; then
  EXT="$ADOBE/CEP/extensions/com.chibi.character"
  rm -rf "$EXT"
  mkdir -p "$(dirname "$EXT")"
  cp -R "$HERE/panel" "$EXT"
  echo "Đã cài panel vào: $EXT"
  echo "Panel chưa được ký số. Xem HUONG-DAN.md, mục 'Bật panel', để Animate cho phép nạp panel."
fi
echo "Khởi động lại Animate để thấy lệnh trong menu Commands."
