"""Định nghĩa chuyển động (hình thái) cho nhân vật chibi và bộ giải ra khung khoá theo từng bộ phận.

Một chuyển động gồm:
  label   tên hiển thị trên nút
  color   màu nút trong panel
  tween   False = khoá "giữ" (hold, nhảy khung), True = classic tween giữa các khoá
  length  số khung của đoạn (đi bộ: 21 khung, khung 20 trùng khung 0 để khép vòng lặp 0–19)
  keys    danh sách (khung, {đích: biến đổi})

Đích (target):
  tên bộ phận   "dau", "than", "tay", "do-vat", "chan-trai", "chan-phai", "bung", "hao-quang", "anh-sang"...
                biến đổi quanh pivot của chính bộ phận đó
  "@upper"      mọi bộ phận trừ chân và bộ phận đứng yên, biến đổi quanh điểm tựa BASE của nhân vật
  "@all"        mọi bộ phận trừ bộ phận đứng yên, quanh BASE

Biến đổi: dx, dy (px), r (độ, dương = theo chiều kim đồng hồ), sx, sy (tỉ lệ), a (độ đục 0–100, giá trị tuyệt đối).
Bộ phận ẩn khi nghỉ (RIG "hidden", vd "tay"): độ đục mặc định 0, chuyển động nào cần thì đặt "a": 100.
Bộ phận nhân vật không có thì bỏ qua, nên một chuyển động chung dùng được cho mọi nhân vật.
"""
import math

GENERIC = {
    "run-ray": {
        "label": "Run rẩy", "color": "#e5667a", "tween": False, "length": 10,
        "keys": [
            (0, {}),
            (2, {"@upper": {"dx": -1.5}, "dau": {"r": -2}}),
            (4, {"@upper": {"dx": 1.5}, "dau": {"r": 2}}),
            (6, {"@upper": {"dx": -1.5}, "dau": {"r": -2}}),
            (8, {"@upper": {"dx": 1.5}, "dau": {"r": 2}}),
        ],
    },
    "gat-dau": {
        "label": "Gật đầu", "color": "#f0ad3c", "tween": False, "length": 12,
        "keys": [
            (0, {}),
            (3, {"dau": {"dy": 5, "sy": 0.96}}),
            (6, {}),
            (9, {"dau": {"dy": 5, "sy": 0.96}}),
        ],
    },
    "lac-dau": {
        "label": "Lắc đầu", "color": "#5aa0e0", "tween": False, "length": 12,
        "keys": [
            (0, {}),
            (3, {"dau": {"r": -9}}),
            (6, {}),
            (9, {"dau": {"r": 9}}),
        ],
    },
    "giat-minh": {
        "label": "Giật mình", "color": "#9b8fe0", "tween": False, "length": 14,
        "keys": [
            (0, {}),
            (2, {"@upper": {"sx": 1.05, "sy": 0.92}}),
            (4, {"@all": {"dy": -14}, "@upper": {"sx": 0.95, "sy": 1.06},
                 "dau": {"dy": -3}, "tay": {"dy": -6}, "do-vat": {"dy": -6}}),
            (7, {"@upper": {"sx": 1.03, "sy": 0.96}, "dau": {"r": 3}}),
            (10, {}),
        ],
    },
    "di-bo": {
        "label": "Đi bộ", "color": "#6fb36f", "tween": True, "length": 21,
        "keys": [
            (0, {}),
            (5, {"chan-trai": {"dy": -7}, "@upper": {"dy": -3, "r": 1.5}, "dau": {"r": -2}}),
            (10, {}),
            (15, {"chan-phai": {"dy": -7}, "@upper": {"dy": -3, "r": -1.5}, "dau": {"r": 2}}),
            (20, {}),
        ],
    },
}

SPECIFIC = {
    "01-quan-am": {
        "ray-nuoc": {
            "label": "Rảy nước cam lồ", "tween": True, "length": 21,
            "keys": [
                (0, {}),
                (6, {"do-vat": {"r": -40, "dy": -5}, "tay": {"dy": -5}, "dau": {"r": -3}, "hao-quang": {"sx": 1.04, "sy": 1.04}}),
                (10, {"do-vat": {"r": -20, "dy": -3}, "tay": {"dy": -3}, "dau": {"r": -3}, "hao-quang": {"sx": 1.02, "sy": 1.02}}),
                (14, {"do-vat": {"r": -40, "dy": -5}, "tay": {"dy": -5}, "dau": {"r": -3}, "hao-quang": {"sx": 1.04, "sy": 1.04}}),
                (20, {}),
            ],
        },
    },
    "02-nhu-lai": {
        "phat-hao-quang": {
            "label": "Phát hào quang", "tween": True, "length": 21,
            "keys": [
                (0, {}),
                (10, {"hao-quang": {"sx": 1.1, "sy": 1.1, "a": 60}, "tay": {"dy": -4}}),
                (20, {}),
            ],
        },
    },
    "03-ngo-khong": {
        "xoay-gay": {
            "label": "Xoay gậy", "tween": True, "length": 19,
            "keys": [(i * 3, {"do-vat": {"r": i * 60}, "@all": {"dy": -3 if i % 2 else 0}}) for i in range(7)],
        },
    },
    "04-duong-tang": {
        "rung-tich-truong": {
            "label": "Rung tích trượng", "tween": False, "length": 10,
            "keys": [
                (0, {}),
                (2, {"do-vat": {"dy": -6, "r": -3}, "tay": {"dy": -6}, "dau": {"dy": 1}}),
                (4, {}),
                (6, {"do-vat": {"dy": -6, "r": 3}, "tay": {"dy": -6}, "dau": {"dy": 1}}),
                (8, {}),
            ],
        },
    },
    "05-bat-gioi": {
        "rung-bung": {
            "label": "Rung bụng cười", "tween": False, "length": 10,
            "keys": [
                (0, {}),
                (2, {"bung": {"sx": 1.08, "sy": 1.04}, "dau": {"r": -4, "dy": -2}}),
                (4, {"dau": {"r": 4}}),
                (6, {"bung": {"sx": 1.08, "sy": 1.04}, "dau": {"r": -4, "dy": -2}}),
                (8, {"dau": {"r": 4}}),
            ],
        },
    },
    "06-sa-tang": {
        "dam-xeng": {
            "label": "Dậm xẻng", "tween": True, "length": 15,
            "keys": [
                (0, {}),
                (6, {"do-vat": {"dy": -16}, "tay": {"dy": -16}, "@upper": {"sx": 0.98, "sy": 1.03}}),
                (8, {"do-vat": {"dy": 2}, "tay": {"dy": 2}, "@upper": {"sx": 1.04, "sy": 0.95}}),
                (14, {}),
            ],
        },
    },
    "07-bach-long-ma": {
        "hi-vang": {
            "label": "Hí vang", "tween": True, "length": 21,
            "keys": [
                (0, {}),
                (6, {"@all": {"r": -14}, "dau": {"r": -12}}),
                (14, {"@all": {"r": -14}, "dau": {"r": -8}}),
                (20, {}),
            ],
        },
    },
    "08-edison": {
        "bat-den": {
            "label": "Bật đèn", "tween": False, "length": 16,
            "keys": [
                (0, {"anh-sang": {"a": 0}}),
                (4, {"anh-sang": {"a": 0}, "dau": {"r": 3}}),
                (7, {"anh-sang": {"a": 100}, "do-vat": {"dy": -6}, "tay": {"dy": -6}, "dau": {"r": -4, "dy": -2}}),
                (10, {"anh-sang": {"a": 40}, "do-vat": {"dy": -6}, "tay": {"dy": -6}, "dau": {"r": -4, "dy": -2}}),
                (13, {"anh-sang": {"a": 100}, "do-vat": {"dy": -6}, "tay": {"dy": -6}}),
            ],
        },
    },
}

IDENT = [0.0, 0.0, 0.0, 1.0, 1.0, 100.0]


def _apply_group(t, gt, p, base):
    """Cộng biến đổi nhóm gt (quanh base) vào biến đổi bộ phận t (quanh pivot p)."""
    r = gt.get("r", 0.0)
    sx, sy = gt.get("sx", 1.0), gt.get("sy", 1.0)
    rad = math.radians(r)
    vx, vy = p[0] - base[0], p[1] - base[1]
    nx = math.cos(rad) * sx * vx - math.sin(rad) * sy * vy
    ny = math.sin(rad) * sx * vx + math.cos(rad) * sy * vy
    t[0] += nx - vx + gt.get("dx", 0.0)
    t[1] += ny - vy + gt.get("dy", 0.0)
    t[2] += r
    t[3] *= sx
    t[4] *= sy
    t[5] *= gt.get("a", 100.0) / 100.0


def _apply_own(t, ot):
    t[0] += ot.get("dx", 0.0)
    t[1] += ot.get("dy", 0.0)
    t[2] += ot.get("r", 0.0)
    t[3] *= ot.get("sx", 1.0)
    t[4] *= ot.get("sy", 1.0)
    if "a" in ot:
        t[5] = float(ot["a"])   # độ đục riêng là giá trị tuyệt đối (để hiện được bộ phận đang ẩn)


def resolve(motion, part_names, pivot_of, base, follow, static, hidden=()):
    """Trả về {"keys": [{"f": khung, "t": {bộ phận: [dx,dy,r,sx,sy,a]}}], "parts": [...]} đã giải sẵn."""
    leaders = [p for p in part_names if p not in follow]
    out_keys = []
    touched = set()
    for f, spec in motion["keys"]:
        res = {}
        for p in leaders:
            t = list(IDENT)
            if p in hidden:
                t[5] = 0.0                    # ẩn khi nghỉ: chỉ hiện khi chuyển động đặt "a"
            if p not in static:
                if "@all" in spec:
                    _apply_group(t, spec["@all"], pivot_of(p), base)
                if "@upper" in spec and not p.startswith("chan-"):
                    _apply_group(t, spec["@upper"], pivot_of(p), base)
            if p in spec:
                _apply_own(t, spec[p])
            res[p] = t
        for p in part_names:
            if p in follow and follow[p] in res:
                t = list(res[follow[p]])      # đi theo bộ phận chủ...
                if p in spec:
                    _apply_own(t, spec[p])    # ...rồi cộng thêm biến đổi riêng (vd anh-sang tắt/bật)
                res[p] = t
        for p, t in res.items():
            if any(abs(a - b) > 1e-6 for a, b in zip(t, IDENT)):
                touched.add(p)
        out_keys.append((f, res))
    # chỉ giữ bộ phận có cử động (thêm cả bộ phận theo của chúng)
    used = [p for p in part_names if p in touched or (p in follow and follow[p] in touched)]
    keys = [{"f": f, "t": {p: [round(v, 3) for v in res[p]] for p in used}} for f, res in out_keys]
    return {"parts": used, "keys": keys}


def build_character(key, parts, pivot_of, base, follow, static, hidden=()):
    """Giải toàn bộ chuyển động chung + riêng cho một nhân vật."""
    motions, specific = {}, []
    for mid, m in GENERIC.items():
        r = resolve(m, parts, pivot_of, base, follow, static, hidden)
        motions[mid] = {"label": m["label"], "color": m["color"], "tween": m["tween"], "length": m["length"], **r}
    for mid, m in SPECIFIC.get(key, {}).items():
        r = resolve(m, parts, pivot_of, base, follow, static, hidden)
        motions[mid] = {"label": m["label"], "color": m.get("color", "#d9a441"), "tween": m["tween"],
                        "length": m["length"], **r}
        specific.append(mid)
    return motions, specific
