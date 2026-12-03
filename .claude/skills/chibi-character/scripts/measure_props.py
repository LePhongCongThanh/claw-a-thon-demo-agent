#!/usr/bin/env python3
"""Đo kích thước đồ vật cầm tay trong SVG nhân vật và so với quy tắc cân đối.

Dùng:  python3 measure_props.py file1.svg [file2.svg ...]

Đồ vật cần đo phải nằm trong nhóm có class "prop" (và nên có data-prop="ten-do-vat"), ví dụ:
  <g class="keep-stroke prop" data-prop="bong-den" transform="...">...</g>
Script mở SVG bằng Chrome headless, lấy khung bao thật (đã tính transform), cộng thêm nét viền,
rồi so với khoảng cho phép: cạnh lớn nhất từ 32px (gấp đôi bàn tay Ø16) đến 49px (2/3 đầu Ø74).
"""
import html, json, os, re, subprocess, sys, tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HEAD = 74          # đường kính đầu chuẩn
HAND = 16          # đường kính bàn tay
MIN = 2 * HAND     # 32: nhỏ hơn thì khó nhận ra, bị bàn tay lấn át
MAX = round(HEAD * 2 / 3)  # 49: to hơn thì tranh chỗ với khuôn mặt
STROKE = 3         # nét viền ngoài, cộng vào khung bao

JS = """
<script>
const out = [];
for (const g of document.querySelectorAll('svg .prop')) {
  const svg = g.ownerSVGElement.getBoundingClientRect();
  const r = g.getBoundingClientRect();
  out.push({name: g.dataset.prop || '(không tên)', w: r.width, h: r.height,
            x: r.left - svg.left, y: r.top - svg.top});
}
document.getElementById('out').textContent = JSON.stringify(out);
</script>
"""

def measure(path):
    svg = open(path, encoding="utf-8").read()
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(f"<!doctype html><html><body style='margin:0'>{svg}<pre id='out'></pre>{JS}</body></html>")
        tmp = f.name
    try:
        dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--virtual-time-budget=2000",
                              "--dump-dom", "file://" + tmp], capture_output=True, text=True, timeout=60).stdout
    finally:
        os.unlink(tmp)
    m = re.search(r"<pre id=\"out\">(.*?)</pre>", dom, re.S)
    return json.loads(html.unescape(m.group(1))) if m and m.group(1) else []

def main(files):
    if not os.path.exists(CHROME):
        sys.exit(f"Không tìm thấy Chrome tại {CHROME}")
    bad = False
    for p in files:
        props = measure(p)
        if not props:
            print(f"{os.path.basename(p)}: không có đồ vật nào gắn class 'prop'")
            continue
        for it in props:
            w, h = it["w"] + STROKE, it["h"] + STROKE
            big = max(w, h)
            if big < MIN:
                verdict = f"QUÁ NHỎ (< {MIN}px): phóng to"
                bad = True
            elif big > MAX:
                verdict = f"QUÁ TO (> {MAX}px): thu nhỏ"
                bad = True
            else:
                verdict = "OK"
            print(f"{os.path.basename(p)} · {it['name']}: {w:.0f}×{h:.0f}px, cạnh lớn nhất {big:.0f}px "
                  f"= {big/HEAD:.2f} đầu = {big/HAND:.1f} bàn tay → {verdict}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1:])
