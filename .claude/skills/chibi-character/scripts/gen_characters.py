"""Dựng nhân vật chibi "hạt đậu" thành SVG.

Dùng:  python3 gen_characters.py <thư-mục-xuất> [mã1,mã2,...]
  - Không có danh sách mã: xuất tất cả nhân vật + sheet 00-tat-ca.svg (7 nhân vật Tây Du Ký).
  - Có danh sách mã (vd 08-edison): chỉ xuất các nhân vật đó.

Thêm nhân vật mới: viết một khối `g = [] ... chars["NN-ten"] = ("Tên", g)` trước phần `dedupe`,
dùng các helper face(), body(), hand(), staff(), feet() và hằng K, S, SKIN.
Số đo chuẩn: xem references/style-spec.md.
"""
import os, sys, math, re
W, H = 220, 300
K = "#2b2b2b"
S = f'stroke="{K}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"'
SKIN = "#fde6d4"

def face(cx, cy, open_eyes=False, mouth="smile", blush=True, gap=13):
    s = ""
    if open_eyes:
        for d in (-gap, gap):
            s += f'<circle cx="{cx+d}" cy="{cy}" r="4.2" fill="{K}"/><circle cx="{cx+d+1.2}" cy="{cy-1.3}" r="1.3" fill="#fff"/>'
    else:
        for d in (-gap, gap):
            s += f'<path d="M{cx+d-6} {cy+1} Q{cx+d} {cy-5} {cx+d+6} {cy+1}" fill="none" {S} stroke-width="2.6"/>'
    if blush:
        for d in (-gap-5, gap+5):
            s += f'<ellipse cx="{cx+d}" cy="{cy+10}" rx="6" ry="3.5" fill="#f7a8a8" opacity="0.8"/>'
    if mouth == "smile":
        s += f'<path d="M{cx-5} {cy+14} Q{cx} {cy+18} {cx+5} {cy+14}" fill="none" {S} stroke-width="2.4"/>'
    elif mouth == "flat":
        s += f'<path d="M{cx-4} {cy+15} H{cx+4}" {S} stroke-width="2.4"/>'
    return s

def body(cx, top, bottom, half, fill, extra=""):
    return (f'<path d="M{cx-half} {top} Q{cx-half-6} {bottom-30} {cx-half+2} {bottom-6} Q{cx-half+6} {bottom} {cx-half+16} {bottom} '
            f'H{cx+half-16} Q{cx+half-6} {bottom} {cx+half-2} {bottom-6} Q{cx+half+6} {bottom-30} {cx+half} {top} '
            f'Q{cx} {top-14} {cx-half} {top} Z" fill="{fill}" {S} {extra}/>')

def hand(x, y, r=7):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SKIN}" {S} stroke-width="3"/>'

def staff(x, y1, y2, color="#8a5a34", w=7):
    return f'<rect x="{x-w/2}" y="{y1}" width="{w}" height="{y2-y1}" rx="{w/2}" fill="{color}" {S} stroke-width="3"/>'

def P(name):
    """Đánh dấu bắt đầu một bộ phận (layer khi dựng rig cho Adobe Animate)."""
    return f"<!--part:{name}-->"

def feet(cx, y, color=K):
    return P("chan-trai") + f'<ellipse cx="{cx-14}" cy="{y}" rx="12" ry="5" fill="{color}"/>' + P("chan-phai") + f'<ellipse cx="{cx+14}" cy="{y}" rx="12" ry="5" fill="{color}"/>'

# ---------------------------------------------------------------------------
# GÓC 3/4 (chuẩn cho nhân vật mới từ 12/2026): mặt hướng sang phải, không cánh tay,
# mặc định không vẽ miệng, 6 biểu cảm. 8 nhân vật cũ (LEGACY_FRONT) vẫn là góc chính diện.
LEGACY_FRONT = {"01-quan-am", "02-nhu-lai", "03-ngo-khong", "04-duong-tang", "05-bat-gioi",
                "06-sa-tang", "07-bach-long-ma", "08-edison"}
TURN = 8            # tâm mặt lệch sang phải so với tâm đầu
FRONT = 118         # trục mặt trước của thân (cúc áo, cổ áo, thắt nơ) khi nhân vật quay 3/4
PIVOTS_34 = {"chan-trai": (99, 267), "chan-phai": (125, 268)}
EXPRESSIONS = {      # mã -> nhãn
    "binh-thuong": "Bình thường", "vui": "Vui", "buon": "Buồn",
    "gian": "Giận", "ngac-nhien": "Ngạc nhiên", "so": "Sợ",
}
FACES = {}          # mã nhân vật -> (cx, cy, kwargs) để vẽ lại mặt theo từng biểu cảm

def _eye_dot(x, y, r, w):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r*w:.2f}" ry="{r}" fill="{K}"/>'
            f'<circle cx="{x+1.1*w:.2f}" cy="{y-1.3}" r="1.3" fill="#fff"/>')

def face34(cx, cy, expr="binh-thuong", gap=12, blush=True):
    """Mặt góc 3/4 hướng phải. (cx, cy) là tâm ĐẦU và độ cao mặt (như face()); mặt tự lệch TURN px.
    Mắt gần (trái) rộng đủ, mắt xa (phải) hẹp 85%. Chỉ biểu cảm khác 'binh-thuong' mới có miệng."""
    if expr not in EXPRESSIONS:
        raise ValueError(f"biểu cảm '{expr}' không có; chọn: {', '.join(EXPRESSIONS)}")
    fx, fy = cx + TURN, cy
    eyes = ((fx - gap, 1.0, 1), (fx + gap, 0.85, -1))   # (x, độ rộng, hướng phía trong: +1 = sang phải)
    s = ""
    blush_a = {"binh-thuong": 0.8, "vui": 0.95, "buon": 0.5, "ngac-nhien": 0.8}.get(expr, 0) if blush else 0
    if blush_a:
        s += f'<ellipse cx="{fx-gap-6}" cy="{fy+10}" rx="6" ry="3.5" fill="#f7a8a8" opacity="{blush_a}"/>'
        s += f'<ellipse cx="{fx+gap+5}" cy="{fy+10}" rx="4.5" ry="3.2" fill="#f7a8a8" opacity="{blush_a}"/>'
    for x, w, inn in eyes:
        hw = 6 * w
        if expr in ("binh-thuong", "vui"):
            up = 7 if expr == "vui" else 5
            s += f'<path d="M{x-hw:.2f} {fy+1} Q{x} {fy-up} {x+hw:.2f} {fy+1}" fill="none" {S} stroke-width="2.6"/>'
        elif expr == "ngac-nhien":
            s += _eye_dot(x, fy - 1, 4.8, w)
            s += f'<path d="M{x-hw:.2f} {fy-12} Q{x} {fy-17} {x+hw:.2f} {fy-12}" fill="none" {S} stroke-width="2.4"/>'
        else:
            r = {"buon": 3.4, "gian": 3.6, "so": 3.0}[expr]
            s += _eye_dot(x, fy, r, w)
            lo, hi = (fy - 8, fy - 13) if expr != "gian" else (fy - 12, fy - 7)
            # lông mày: đầu phía trong cao (buồn, sợ) hoặc thấp (giận)
            x_out, x_in = x - inn * hw, x + inn * hw
            sw = 3.5 if expr == "gian" else 2.6
            s += f'<path d="M{x_out:.2f} {lo} L{x_in:.2f} {hi}" fill="none" {S} stroke-width="{sw}"/>'
    mx = fx + 1
    if expr == "vui":
        s += f'<path d="M{mx-6} {fy+12} Q{mx} {fy+23} {mx+6} {fy+12} Z" fill="#a33a32" {S} stroke-width="2.2"/>'
    elif expr == "buon":
        s += f'<path d="M{mx-4} {fy+17} Q{mx} {fy+13} {mx+4} {fy+17}" fill="none" {S} stroke-width="2.4"/>'
        s += f'<path d="M{fx-gap-2} {fy+6} Q{fx-gap-5} {fy+12} {fx-gap-2} {fy+13} Q{fx-gap+1} {fy+12} {fx-gap-2} {fy+6} Z" fill="#9cc9e8" stroke="#5b8fb8" stroke-width="1.5"/>'
    elif expr == "gian":
        s += f'<path d="M{mx-5} {fy+17} Q{mx} {fy+12} {mx+5} {fy+17}" fill="none" {S} stroke-width="2.6"/>'
        ax, ay = fx + 20, fy - 30   # dấu nổi gân
        s += (f'<path d="M{ax-6} {ay-2} Q{ax-2} {ay-2} {ax-2} {ay-6} M{ax+2} {ay-6} Q{ax+2} {ay-2} {ax+6} {ay-2} '
              f'M{ax+6} {ay+2} Q{ax+2} {ay+2} {ax+2} {ay+6} M{ax-2} {ay+6} Q{ax-2} {ay+2} {ax-6} {ay+2}" '
              f'fill="none" stroke="#c0392b" stroke-width="2.4" stroke-linecap="round"/>')
    elif expr == "ngac-nhien":
        s += f'<ellipse cx="{mx}" cy="{fy+16}" rx="3.2" ry="4.2" fill="#a33a32" {S} stroke-width="2.2"/>'
    elif expr == "so":
        s += (f'<path d="M{mx-7} {fy+16} q2 -3 3.5 0 t3.5 0 t3.5 0 t3.5 0" fill="none" {S} stroke-width="2.2"/>')
        dx_, dy_ = fx + 27, fy - 16  # giọt mồ hôi
        s += f'<path d="M{dx_} {dy_-7} Q{dx_+5} {dy_+1} {dx_} {dy_+3} Q{dx_-5} {dy_+1} {dx_} {dy_-7} Z" fill="#9cc9e8" stroke="#5b8fb8" stroke-width="1.6"/>'
    return s

def face_part(key, cx, cy, expr="binh-thuong", **kw):
    """Gắn nhãn bộ phận 'mat' và vẽ mặt 3/4. Ghi lại để xuất đủ 6 biểu cảm cho nhân vật `key`."""
    FACES[key] = (cx, cy, kw)
    return P("mat") + face34(cx, cy, expr, **kw)

def with_expression(key, g, expr):
    """Trả về bản sao danh sách phần tử của nhân vật với mặt đổi sang biểu cảm `expr`."""
    cx, cy, kw = FACES[key]
    old, new = face34(cx, cy, "binh-thuong", **kw), face34(cx, cy, expr, **kw)
    return [x.replace(old, new) for x in g]

def ear34(cx, cy, fill=None):
    """Tai phía sau (bên trái) khi quay 3/4. Vẽ SAU đầu, TRƯỚC tóc. Tai bên phải bị đầu che nên không vẽ."""
    fill = fill or SKIN
    return (f'<path d="M{cx-27} {cy-1} Q{cx-35} {cy+6} {cx-26} {cy+14} Q{cx-21} {cy+7} {cx-27} {cy-1} Z" fill="{fill}" {S} stroke-width="3"/>'
            f'<path d="M{cx-28} {cy+4} Q{cx-25} {cy+7} {cx-27} {cy+10}" fill="none" stroke="#e0a98f" stroke-width="1.8" stroke-linecap="round"/>')

def feet34(cx, y, color=K):
    """Hai bàn chân góc 3/4: chân sau (trái) hơi cao và nhỏ, cả hai mũi chân hướng sang phải."""
    return (P("chan-trai") + f'<ellipse cx="{cx-11}" cy="{y-1}" rx="11" ry="4.5" fill="{color}"/>'
            + P("chan-phai") + f'<ellipse cx="{cx+15}" cy="{y}" rx="12.5" ry="5" fill="{color}"/>')

chars = {}
cx = 110

# 1. Quan Âm
g = []
g.append(P("hao-quang"))
g.append(f'<circle cx="{cx}" cy="98" r="64" fill="#f4d27a" {S}/>')
g.append(f'<circle cx="{cx}" cy="98" r="56" fill="#f9e3a6" stroke="none"/>')
g.append(P("toc-sau"))
g.append(f'<path d="M62 100 Q58 42 {cx} 38 Q162 42 158 100 L160 200 Q150 212 140 200 L80 200 Q70 212 60 200 Z" fill="#1f1f1f" {S}/>')
g.append(feet(cx, 268))
g.append(P("than"))
g.append(body(cx, 140, 266, 40, "#fbfaf4"))
g.append(f'<path d="M92 140 L{cx} 172 L128 140" fill="none" {S} stroke-width="2.5"/>')
g.append(f'<path d="M78 200 Q{cx} 214 142 200" fill="none" stroke="#9cc9e8" stroke-width="5"/>')
g.append(f'<path d="M84 150 Q78 200 86 240" fill="none" {S} stroke-width="2.5"/>')
g.append(f'<path d="M136 150 Q142 200 134 240" fill="none" {S} stroke-width="2.5"/>')
g.append(P("dau"))
g.append(f'<circle cx="{cx}" cy="100" r="37" fill="{SKIN}" {S}/>')
g.append(f'<path d="M73 104 Q70 60 {cx} 58 Q150 60 147 104 Q140 76 {cx+2} 72 Q{cx} 80 {cx-2} 72 Q80 76 73 104 Z" fill="#1f1f1f" {S} stroke-width="2.5"/>')
g.append(f'<path d="M94 60 L98 44 L104 54 L{cx} 40 L116 54 L122 44 L126 60 Z" fill="#f2c14e" {S} stroke-width="2.5"/>')
g.append(f'<circle cx="{cx}" cy="52" r="3" fill="#e0524a"/>')
g.append(face(cx, 104, mouth="smile"))
g.append(P("do-vat"))
# vase + willow — scale 0.68 quanh tay cầm (~24×47px, trong khoảng 32–49px)
g.append('<g class="keep-stroke prop" data-prop="binh-cam-lo" transform="translate(150 181) scale(0.68) translate(-150 -186)">')
g.append(f'<path d="M150 150 Q152 136 160 128" fill="none" stroke="#5f9e4a" stroke-width="2.5"/>')
for (lx, ly, a) in [(156, 136, -40), (162, 128, 30), (150, 144, -60)]:
    g.append(f'<ellipse cx="{lx}" cy="{ly}" rx="7" ry="3" fill="#8cc76a" stroke="#4d8a3a" stroke-width="1.5" transform="rotate({a} {lx} {ly})"/>')
g.append(f'<path d="M144 152 H156 L154 160 Q166 172 158 186 H142 Q134 172 146 160 Z" fill="#e9f3fb" {S} stroke-width="3"/>')
g.append('</g>')
g.append(P("tay"))
g.append(hand(150, 186))
chars["01-quan-am"] = ("Quan Âm", g)

# 2. Như Lai
g = []
g.append(P("hao-quang"))
g.append(f'<path d="M{cx} 30 Q178 34 172 140 Q170 210 150 240 H70 Q50 210 48 140 Q42 34 {cx} 30 Z" fill="#f4d27a" {S}/>')
g.append(f'<path d="M{cx} 42 Q164 46 160 140 Q158 200 144 230 H76 Q62 200 60 140 Q56 46 {cx} 42 Z" fill="#f9e3a6" stroke="none"/>')
g.append(P("hoa-sen"))
# lotus
for i, (px, a) in enumerate([(62, -35), (84, -15), (136, 15), (158, 35)]):
    g.append(f'<ellipse cx="{px}" cy="262" rx="16" ry="11" fill="#f7b6c8" {S} stroke-width="2.5" transform="rotate({a} {px} 262)"/>')
g.append(f'<ellipse cx="{cx}" cy="262" rx="18" ry="12" fill="#f9c6d4" {S} stroke-width="2.5"/>')
g.append(f'<path d="M58 252 Q{cx} 270 162 252" fill="none" stroke="none"/>')
g.append(P("than"))
g.append(body(cx, 140, 254, 40, "#c8452e"))
g.append(f'<path d="M72 150 Q90 150 {cx+6} 254 L80 254 Q70 220 72 150 Z" fill="#e9a23b" {S} stroke-width="2.5"/>')
g.append(f'<path d="M84 140 Q100 190 142 210" fill="none" stroke="#e9a23b" stroke-width="6"/>')
for y in (190, 220):
    g.append(f'<path d="M100 {y} Q120 {y+6} 140 {y-2}" fill="none" stroke="#9c2f1f" stroke-width="2"/>')
g.append(P("dau"))
# ears
g.append(f'<ellipse cx="73" cy="110" rx="7" ry="16" fill="{SKIN}" {S} stroke-width="3"/>')
g.append(f'<ellipse cx="147" cy="110" rx="7" ry="16" fill="{SKIN}" {S} stroke-width="3"/>')
g.append(f'<circle cx="{cx}" cy="100" r="37" fill="{SKIN}" {S}/>')
g.append(f'<path d="M73 96 Q72 60 {cx} 58 Q148 60 147 96 Q130 82 {cx} 82 Q90 82 73 96 Z" fill="#33407a" {S} stroke-width="3"/>')
g.append(f'<ellipse cx="{cx}" cy="56" rx="17" ry="13" fill="#33407a" {S} stroke-width="3"/>')
for (dx, dy) in [(-22, 74), (-10, 70), (2, 68), (14, 70), (26, 75), (-30, 84), (32, 85), (-16, 79), (8, 77), (20, 80), (-5, 52), (6, 54), (-8, 60), (4, 61)]:
    g.append(f'<circle cx="{cx+dx}" cy="{dy}" r="2" fill="#6b79b8"/>')
g.append(f'<circle cx="{cx}" cy="90" r="2.6" fill="#e0524a"/>')
g.append(face(cx, 106, mouth="smile"))
g.append(P("tay"))
# raised hand
g.append(f'<path d="M140 190 Q156 180 154 160" fill="none" stroke="#c8452e" stroke-width="12" stroke-linecap="round"/>')
g.append(f'<rect x="145" y="132" width="20" height="30" rx="9" fill="{SKIN}" {S} stroke-width="3"/>')
g.append(f'<path d="M150 136 V148 M155 134 V148 M160 136 V148" stroke="#d9b39a" stroke-width="1.5"/>')
chars["02-nhu-lai"] = ("Như Lai", g)

# 3. Ngộ Không
g = []
g.append(P("duoi"))
g.append(f'<path d="M78 232 Q30 236 32 196 Q36 166 62 176 Q70 186 58 194 Q50 184 46 198 Q48 222 80 216" fill="#b5733c" {S}/>')
g.append(P("do-vat"))
g.append(staff(160, 34, 268, "#c0392b", 8))
g.append(f'<rect x="155" y="34" width="10" height="16" rx="3" fill="#f2c14e" {S} stroke-width="3"/>')
g.append(f'<rect x="155" y="252" width="10" height="16" rx="3" fill="#f2c14e" {S} stroke-width="3"/>')
g.append(feet(cx, 268))
g.append(P("than"))
g.append(body(cx, 140, 266, 40, "#f2a93b"))
g.append(f'<path d="M72 210 H148 L150 262 Q{cx} 270 70 262 Z" fill="#e27a24" {S} stroke-width="3"/>')
g.append(f'<path d="M88 140 L{cx} 176 L132 140" fill="#f6d36b" {S} stroke-width="2.5"/>')
g.append(f'<rect x="70" y="200" width="80" height="10" fill="#7a3d1c" {S} stroke-width="2.5"/>')
g.append(P("tay"))
g.append(hand(160, 190))
g.append(P("dau"))
# head
g.append(f'<circle cx="70" cy="104" r="12" fill="#f4c7a5" {S} stroke-width="3"/>')
g.append(f'<circle cx="150" cy="104" r="12" fill="#f4c7a5" {S} stroke-width="3"/>')
g.append(f'<circle cx="{cx}" cy="100" r="39" fill="#b5733c" {S}/>')
g.append(f'<path d="M84 112 Q82 84 98 86 Q{cx} 92 122 86 Q138 84 136 112 Q134 136 {cx} 138 Q86 136 84 112 Z" fill="#f4c7a5" {S} stroke-width="2.5"/>')
g.append(f'<path d="M74 82 Q{cx} 62 146 82" fill="none" stroke="{K}" stroke-width="10" stroke-linecap="round"/>')
g.append(f'<path d="M74 82 Q{cx} 62 146 82" fill="none" stroke="#f2c14e" stroke-width="6" stroke-linecap="round"/>')
g.append(f'<circle cx="{cx}" cy="72" r="4" fill="#e0524a" {S} stroke-width="2"/>')
for d in (-12, 12):
    g.append(f'<ellipse cx="{cx+d}" cy="104" rx="6" ry="5" fill="#e0524a" opacity="0.55"/>')
g.append(face(cx, 104, open_eyes=True, mouth="smile", blush=False, gap=12))
chars["03-ngo-khong"] = ("Tôn Ngộ Không", g)

# 4. Đường Tăng
g = []
g.append(P("do-vat"))
g.append(staff(158, 46, 268, "#8a5a34", 6))
g.append(f'<circle cx="158" cy="40" r="13" fill="none" stroke="{K}" stroke-width="7"/>')
g.append(f'<circle cx="158" cy="40" r="13" fill="none" stroke="#f2c14e" stroke-width="3.5"/>')
g.append(f'<path d="M158 22 L162 28 H154 Z" fill="#f2c14e" {S} stroke-width="2"/>')
for (rx, ry) in [(146, 46), (170, 46)]:
    g.append(f'<circle cx="{rx}" cy="{ry}" r="4" fill="none" stroke="#c99a2e" stroke-width="2.5"/>')
g.append(feet(cx, 268))
g.append(P("than"))
g.append(body(cx, 140, 266, 40, "#d9543a"))
# kasaya grid
for x in range(78, 150, 14):
    g.append(f'<line x1="{x}" y1="146" x2="{x}" y2="262" stroke="#f2c14e" stroke-width="2.5"/>')
for y in range(160, 262, 20):
    g.append(f'<line x1="72" y1="{y}" x2="148" y2="{y}" stroke="#f2c14e" stroke-width="2.5"/>')
g.append(body(cx, 140, 266, 40, "none"))
g.append(f'<path d="M86 140 L104 162 L84 210" fill="none" stroke="#7a2a1c" stroke-width="6"/>')
g.append(P("tay"))
g.append(hand(158, 186))
g.append(P("dau"))
g.append(f'<circle cx="{cx}" cy="102" r="37" fill="{SKIN}" {S}/>')
# five-leaf crown
g.append(f'<path d="M74 86 Q{cx} 72 146 86 L144 74 Q{cx} 62 76 74 Z" fill="#f2c14e" {S} stroke-width="2.5"/>')
for (px, h) in [(82, 18), (96, 24), (110, 28), (124, 24), (138, 18)]:
    g.append(f'<path d="M{px-8} 72 Q{px} {72-h*1.4} {px+8} 72 Z" fill="#f2c14e" {S} stroke-width="2.5"/>')
    g.append(f'<circle cx="{px}" cy="{72-h*0.45}" r="2.6" fill="#e0524a"/>')
g.append(face(cx, 106, mouth="smile"))
chars["04-duong-tang"] = ("Đường Tăng", g)

# 5. Bát Giới
g = []
g.append(P("do-vat"))
g.append(staff(160, 44, 268, "#8a5a34", 6))
g.append(f'<rect x="142" y="30" width="36" height="12" rx="3" fill="#9aa3ad" {S} stroke-width="3"/>')
for x in range(146, 178, 6):
    g.append(f'<line x1="{x}" y1="42" x2="{x}" y2="52" stroke="{K}" stroke-width="2.5"/>')
g.append(feet(cx, 268))
g.append(P("than"))
g.append(body(cx, 140, 266, 42, "#2f3e6b"))
g.append(P("bung"))
g.append(f'<path d="M96 142 Q88 190 98 224 Q{cx} 232 122 224 Q132 190 124 142 Z" fill="#f7c1c1" {S} stroke-width="2.5"/>')
g.append(f'<circle cx="{cx}" cy="196" r="2" fill="{K}"/>')
g.append(P("that-lung"))
g.append(f'<rect x="68" y="214" width="84" height="10" fill="#8a5a34" {S} stroke-width="2.5"/>')
g.append(P("tay"))
g.append(hand(160, 190))
g.append(P("dau"))
# head
g.append(f'<path d="M76 72 L66 48 L94 62 Z" fill="#f7c1c1" {S} stroke-width="3"/>')
g.append(f'<path d="M144 72 L154 48 L126 62 Z" fill="#f7c1c1" {S} stroke-width="3"/>')
g.append(f'<circle cx="{cx}" cy="102" r="40" fill="#f7c1c1" {S}/>')
g.append(f'<path d="M104 64 Q106 56 110 62 M112 63 Q116 55 118 63" fill="none" {S} stroke-width="2"/>')
g.append(f'<ellipse cx="{cx+4}" cy="116" rx="17" ry="12" fill="#f4a3a8" {S} stroke-width="3"/>')
g.append(f'<ellipse cx="{cx-2}" cy="116" rx="3" ry="4.5" fill="{K}"/><ellipse cx="{cx+10}" cy="116" rx="3" ry="4.5" fill="{K}"/>')
for d in (-14, 14):
    g.append(f'<circle cx="{cx+d}" cy="96" r="4" fill="{K}"/><circle cx="{cx+d+1.2}" cy="94.7" r="1.3" fill="#fff"/>')
g.append(f'<ellipse cx="84" cy="112" rx="6" ry="3.5" fill="#ef8f96"/><ellipse cx="136" cy="112" rx="6" ry="3.5" fill="#ef8f96"/>')
chars["05-bat-gioi"] = ("Trư Bát Giới", g)

# 6. Sa Tăng
g = []
g.append(P("do-vat"))
g.append(staff(160, 50, 268, "#8a5a34", 6))
g.append(f'<path d="M148 50 Q146 26 160 18 Q174 26 172 50 Q160 44 148 50 Z" fill="#c9ced4" {S} stroke-width="3"/>')
g.append(feet(cx, 268))
g.append(P("than"))
g.append(body(cx, 140, 266, 42, "#3f7d6e"))
g.append(f'<path d="M70 222 H150 L150 262 Q{cx} 270 70 262 Z" fill="#2f5f54" {S} stroke-width="3"/>')
g.append(f'<rect x="68" y="214" width="84" height="9" fill="#7a3d1c" {S} stroke-width="2.5"/>')
# beads
for i in range(11):
    t = math.pi * (0.15 + 0.7 * i / 10)
    bx = cx + math.cos(t) * 40
    by = 150 + math.sin(t) * 48
    g.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5" fill="#6b4226" {S} stroke-width="2"/>')
g.append(P("tay"))
g.append(hand(160, 192))
g.append(P("dau"))
# head
g.append(f'<circle cx="{cx}" cy="100" r="37" fill="{SKIN}" {S}/>')
hair = "".join(f'<circle cx="{cx+math.cos(a)*36:.1f}" cy="{100-abs(math.sin(a))*36:.1f}" r="11" fill="#a6472b" {S} stroke-width="2.5"/>'
               for a in [math.pi*(k/8) for k in range(0, 9)])
g.append(hair)
g.append(f'<path d="M76 84 Q{cx} 66 144 84 L144 92 Q{cx} 78 76 92 Z" fill="#a6472b" stroke="none"/>')
# beard
g.append(f'<path d="M76 104 Q72 150 92 160 Q100 172 {cx} 164 Q120 172 128 160 Q148 150 144 104 Q136 118 124 116 Q{cx} 128 96 116 Q84 118 76 104 Z" fill="#a6472b" {S} stroke-width="3"/>')
for (bx, by) in [(92, 136), (110, 146), (128, 136), (100, 154), (120, 154)]:
    g.append(f'<path d="M{bx-5} {by} q5 -6 10 0" fill="none" stroke="#7a2f1a" stroke-width="2"/>')
g.append(f'<path d="M{cx-5} 122 Q{cx} 126 {cx+5} 122" fill="none" {S} stroke-width="2.4"/>')
# angry brows + eyes
g.append(f'<path d="M88 92 L104 98 M132 92 L116 98" {S} stroke-width="4"/>')
for d in (-13, 13):
    g.append(f'<circle cx="{cx+d}" cy="106" r="3.8" fill="{K}"/>')
chars["06-sa-tang"] = ("Sa Tăng", g)

# 7. Bạch Long Mã
g = []
WH = "#fbfaf6"
g.append(P("duoi"))
g.append(f'<path d="M44 168 Q18 176 22 218 Q26 238 38 232 Q34 204 50 184 Z" fill="#efe2b8" {S}/>')
for grp, legs in (("chan-trai", [(62, 196), (118, 200)]), ("chan-phai", [(82, 200), (138, 196)])):
    g.append(P(grp))
    for (lx, ly) in legs:
        g.append(f'<rect x="{lx-8}" y="{ly}" width="16" height="56" rx="6" fill="{WH}" {S} stroke-width="3"/>')
        g.append(f'<rect x="{lx-9}" y="{ly+48}" width="18" height="14" rx="4" fill="#555" {S} stroke-width="3"/>')
g.append(P("than"))
g.append(f'<ellipse cx="100" cy="176" rx="62" ry="38" fill="{WH}" {S}/>')
g.append(f'<path d="M126 166 Q132 120 146 96 L184 102 Q172 140 160 186 Z" fill="{WH}" {S}/>')
g.append(f'<ellipse cx="100" cy="176" rx="58" ry="34" fill="{WH}" stroke="none"/>')
g.append(P("dau"))
g.append(f'<path d="M140 84 Q150 62 176 66 Q200 72 206 96 Q210 112 198 116 Q184 118 172 110 L152 104 Q138 98 140 84 Z" fill="{WH}" {S}/>')
g.append(f'<path d="M150 72 L150 52 L164 66 Z" fill="{WH}" {S} stroke-width="3"/>')
g.append(f'<path d="M146 72 Q126 96 130 128 Q122 146 126 168 Q138 136 146 114 Q142 96 158 80 Z" fill="#efe2b8" {S} stroke-width="3"/>')
g.append(f'<path d="M170 84 Q176 79 182 84" fill="none" {S} stroke-width="2.6"/>')
g.append(f'<ellipse cx="184" cy="94" rx="5" ry="3" fill="#f7a8a8" opacity="0.8"/>')
g.append(f'<circle cx="200" cy="104" r="2" fill="{K}"/>')
g.append(f'<path d="M162 76 Q184 92 204 100 M176 110 Q182 94 184 84" fill="none" stroke="#c0392b" stroke-width="3"/>')
g.append(f'<path d="M176 110 Q160 140 130 150" fill="none" stroke="#c0392b" stroke-width="2.5"/>')
g.append(P("yen"))
g.append(f'<path d="M66 144 Q100 128 132 144 L128 176 Q100 186 70 176 Z" fill="#c0392b" {S} stroke-width="3"/>')
g.append(f'<path d="M74 150 Q100 138 124 150 L121 170 Q100 178 77 170 Z" fill="none" stroke="#f2c14e" stroke-width="2.5"/>')
g.append(f'<path d="M72 142 Q86 130 96 134" fill="none" stroke="#8a2a1c" stroke-width="7" stroke-linecap="round"/>')
g.append(f'<line x1="100" y1="180" x2="100" y2="208" stroke="#8a5a34" stroke-width="2.5"/><rect x="94" y="206" width="12" height="7" rx="2" fill="#f2c14e" {S} stroke-width="2"/>')
chars["07-bach-long-ma"] = ("Bạch Long Mã", g)

# 8. Edison (ngoài bộ Tây Du Ký)
g = []
SUIT = "#3a3f4b"
g.append(P("anh-sang"))
# glow behind bulb
# BULB scale 0.55: bóng đèn ~22×34px: nhỉnh hơn bàn tay (Ø16), dưới giới hạn 2/3 đầu (≈49px)
g.append('<g class="keep-stroke" transform="translate(166 132) scale(0.55) translate(-166 -132)">')
g.append(f'<circle cx="166" cy="98" r="34" fill="#fff3b0" opacity="0.7"/>')
for a in range(-150, 31, 45):
    r1, r2 = 30, 40
    ax, ay = 166 + math.cos(math.radians(a)) * r1, 98 + math.sin(math.radians(a)) * r1
    bx, by = 166 + math.cos(math.radians(a)) * r2, 98 + math.sin(math.radians(a)) * r2
    g.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#f2c14e" stroke-width="3.5" stroke-linecap="round"/>')
g.append('</g>')
g.append(feet(cx, 268))
g.append(P("than"))
g.append(body(cx, 140, 266, 40, SUIT))
# shirt + lapels
g.append(f'<path d="M92 140 L{cx} 186 L128 140 Q{cx} 134 92 140 Z" fill="#fbfaf4" {S} stroke-width="2.5"/>')
g.append(f'<path d="M84 142 L{cx-2} 192 L96 160 L90 148 Z" fill="#2b2f38" {S} stroke-width="2.5"/>')
g.append(f'<path d="M136 142 L{cx+2} 192 L124 160 L130 148 Z" fill="#2b2f38" {S} stroke-width="2.5"/>')
# bow tie
g.append(f'<path d="M{cx} 148 L96 140 L96 156 Z M{cx} 148 L124 140 L124 156 Z" fill="{K}" {S} stroke-width="2"/>')
g.append(f'<circle cx="{cx}" cy="148" r="3.5" fill="{K}"/>')
# buttons + watch chain
g.append(f'<circle cx="{cx}" cy="206" r="2.6" fill="#8a8f9a"/><circle cx="{cx}" cy="226" r="2.6" fill="#8a8f9a"/>')
g.append(f'<path d="M{cx} 214 Q96 224 82 216" fill="none" stroke="#f2c14e" stroke-width="2.5"/>')
g.append(P("tay-ao"))
# raised arm + hand holding bulb
g.append(f'<path d="M140 190 Q160 176 164 150" fill="none" stroke="{K}" stroke-width="16" stroke-linecap="round"/>')
g.append(f'<path d="M140 190 Q160 176 164 150" fill="none" stroke="{SUIT}" stroke-width="10" stroke-linecap="round"/>')
g.append(P("do-vat"))
g.append('<g class="keep-stroke prop" data-prop="bong-den" transform="translate(166 132) scale(0.55) translate(-166 -132)">')
g.append(f'<rect x="158" y="118" width="16" height="14" rx="2" fill="#c9ced4" {S} stroke-width="3"/>')
g.append(f'<path d="M159 122 H173 M159 127 H173" stroke="#8a8f9a" stroke-width="1.6"/>')
g.append(f'<path d="M160 118 Q146 104 150 88 Q156 70 166 70 Q176 70 182 88 Q186 104 172 118 Z" fill="#fffbe0" {S} stroke-width="3"/>')
g.append(f'<path d="M162 116 V104 L158 96 L163 92 L166 98 L169 92 L174 96 L170 104 V116" fill="none" stroke="#e27a24" stroke-width="2.2" stroke-linejoin="round"/>')
g.append(f'<ellipse cx="157" cy="86" rx="3" ry="6" fill="#ffffff" transform="rotate(20 157 86)"/>')
g.append('</g>')
g.append(P("tay"))
g.append(hand(165, 140, 8))
g.append(P("dau"))
# head
g.append(f'<ellipse cx="73" cy="106" rx="6" ry="9" fill="{SKIN}" {S} stroke-width="3"/>')
g.append(f'<ellipse cx="147" cy="106" rx="6" ry="9" fill="{SKIN}" {S} stroke-width="3"/>')
g.append(f'<circle cx="{cx}" cy="100" r="37" fill="{SKIN}" {S}/>')
# swept silver hair (side part, receding a little)
g.append(f'<path d="M72 102 Q66 70 88 58 Q108 46 132 56 Q152 66 148 100 Q144 86 138 80 Q126 70 104 74 Q96 66 86 76 Q78 86 76 104 Z" fill="#d6d6d6" {S} stroke-width="3"/>')
g.append(f'<path d="M92 62 Q112 58 126 66 M100 56 Q118 52 134 62" fill="none" stroke="#a9a9a9" stroke-width="2"/>')
# bushy brows
g.append(f'<path d="M88 92 Q96 86 104 92" fill="none" stroke="#9a9a9a" stroke-width="4.5" stroke-linecap="round"/>')
g.append(f'<path d="M116 92 Q124 86 132 92" fill="none" stroke="#9a9a9a" stroke-width="4.5" stroke-linecap="round"/>')
g.append(face(cx, 104, mouth="smile"))
chars["08-edison"] = ("Thomas Edison", g)

import re
def dedupe(tag):
    seen = {}
    attrs = list(re.finditer(r'\s([a-zA-Z-]+)="[^"]*"', tag))
    out = tag
    for m in reversed(attrs):
        n = m.group(1)
        if n in seen:
            out = out[:m.start()] + out[m.end():]
        seen[n] = 1
    return out
def wrap(inner, w=W, h=H):
    inner = re.sub(r'<[^>]+>', lambda m: dedupe(m.group(0)), inner)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>.keep-stroke *{{vector-effect:non-scaling-stroke}}</style>{inner}</svg>'


# ---------------------------------------------------------------------------
# RIG: điểm xoay (pivot) của từng bộ phận, dùng cho chuyển động / plugin Animate.
# Toạ độ theo khung 220x300. Bộ phận "theo" (FOLLOW) dùng chung pivot và chuyển động
# với bộ phận chủ. STATIC: bộ phận đứng yên khi cả người chuyển động.
# BASE: điểm tựa của cả nhân vật (giữa hai bàn chân) cho động tác toàn thân.
DEFAULT_PIVOTS = {"dau": (110, 137), "than": (110, 266), "chan-trai": (96, 268), "chan-phai": (124, 268),
                  "hao-quang": (110, 98), "hoa-sen": (110, 262)}
FOLLOW = {"toc-sau": "dau", "duoi": "than", "that-lung": "than", "yen": "than",
          "anh-sang": "do-vat", "tay-ao": "tay", "mat": "dau"}
STATIC = {"hoa-sen"}
RIG = {
    "01-quan-am":      {"pivots": {"tay": (150, 186), "do-vat": (150, 181)}},
    "02-nhu-lai":      {"pivots": {"tay": (140, 190), "hao-quang": (110, 140)}},
    "03-ngo-khong":    {"pivots": {"tay": (160, 190), "do-vat": (160, 190), "dau": (110, 139)}},
    "04-duong-tang":   {"pivots": {"tay": (158, 186), "do-vat": (158, 186), "dau": (110, 139)}},
    "05-bat-gioi":     {"pivots": {"tay": (160, 190), "do-vat": (160, 190), "dau": (110, 142), "bung": (110, 190)}},
    "06-sa-tang":      {"pivots": {"tay": (160, 192), "do-vat": (160, 192)}},
    "07-bach-long-ma": {"kind": "thu-4-chan", "pivots": {"dau": (150, 104), "than": (100, 214), "chan-trai": (90, 200), "chan-phai": (110, 200)},
                        "base": (70, 262)},
    "08-edison":       {"pivots": {"tay": (165, 140), "do-vat": (165, 136)}},
}

def split_parts(g):
    """Tách danh sách phần tử của một nhân vật thành [(tên bộ phận, chuỗi SVG)] theo thứ tự vẽ."""
    src = "\n".join(g)
    chunks = re.split(r"<!--part:([a-z-]+)-->", src)
    parts = []
    if chunks[0].strip():
        parts.append(("chung", chunks[0]))
    for i in range(1, len(chunks), 2):
        parts.append((chunks[i], chunks[i + 1]))
    return parts

def pivot_of(key, part):
    if part in FOLLOW:
        return pivot_of(key, FOLLOW[part])
    pv = RIG.get(key, {}).get("pivots", {})
    if part in pv:
        return pv[part]
    if part in DEFAULT_PIVOTS:
        return DEFAULT_PIVOTS[part]
    raise KeyError(f"{key}: chưa khai báo pivot cho bộ phận '{part}' trong RIG")

def base_of(key):
    return RIG.get(key, {}).get("base", (110, 268))

def hidden_of(key):
    """Bộ phận ẩn ở tư thế nghỉ (vd bàn tay chỉ hiện khi thao tác). Khai báo RIG[key]["hidden"]."""
    return set(RIG.get(key, {}).get("hidden", ()))

def is_humanoid(key):
    """Nhân vật dáng người (kể cả thú đứng hai chân) phải có 6 biểu cảm. Thú bốn chân: RIG kind 'thu-4-chan'."""
    return RIG.get(key, {}).get("kind") != "thu-4-chan"

def rest_view(key, g):
    """Danh sách phần tử ở tư thế nghỉ: bỏ các bộ phận ẩn (vd bàn tay chỉ hiện khi thao tác)."""
    hid = hidden_of(key)
    hid |= {p for p in FOLLOW if FOLLOW[p] in hid}
    if not hid:
        return g
    return [f"<!--part:{n}-->" + c for n, c in split_parts(g) if n not in hid]

def expression_sheet(key):
    """SVG xếp 6 biểu cảm của nhân vật cạnh nhau, có nhãn bên dưới."""
    name, g = chars[key]
    cells = []
    for i, (ex, label) in enumerate(EXPRESSIONS.items()):
        inner = "\n".join(rest_view(key, with_expression(key, g, ex)))
        cells.append(f'<g transform="translate({i*W},0)">{inner}'
                     f'<text x="{W/2}" y="{H+22}" text-anchor="middle" font-family="system-ui,sans-serif" '
                     f'font-size="16" font-weight="700" fill="{K}">{label}</text></g>')
    return wrap("".join(cells), W * len(EXPRESSIONS), H + 34)

def main():
    OUT = sys.argv[1]
    ONLY = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    os.makedirs(OUT, exist_ok=True)

    for k, (name, g) in chars.items():
        if ONLY and k not in ONLY:
            continue
        open(os.path.join(OUT, k + ".svg"), "w").write(wrap("\n".join(rest_view(k, g))))
        if k in FACES:
            open(os.path.join(OUT, k + "-bieu-cam.svg"), "w").write(expression_sheet(k))

    if ONLY:
        print("ok"); return
    sheet = "".join(f'<g transform="translate({i*W},0)">{"".join(g)}</g>' for i, (k, (n, g)) in enumerate(list(chars.items())[:7]))
    open(os.path.join(OUT, "00-tat-ca.svg"), "w").write(wrap(sheet, W * 7, H))
    print("ok")

if __name__ == "__main__":
    main()
