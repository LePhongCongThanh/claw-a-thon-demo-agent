#!/usr/bin/env python3
"""Đóng gói plugin Adobe Animate cho các nhân vật chibi.

Dùng:  python3 build_animate_plugin.py <thư-mục-xuất>      (ví dụ: animate-plugin)

Tạo ra:
  ChibiCharacter/            thư viện + dữ liệu (chép vào Configuration/Commands/ của Animate)
    ChibiLib.jsfl            lõi plugin
    chibi_data.js            bộ phận, pivot, khung khoá đã giải của mọi nhân vật
    parts/<mã>/<bộ-phận>.svg từng bộ phận, khung 220x300, có 2 điểm mốc ở góc
  Commands/Chibi - *.jsfl    lệnh trong menu Commands của Animate
  panel/                     panel HTML (CEP) có các nút như mockup
  preview.html               xem trước mọi chuyển động trên trình duyệt (không cần Animate)
  install.sh, HUONG-DAN.md
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_characters as G   # noqa: E402
import motions as MO         # noqa: E402

CORNERS = ('<rect x="0" y="0" width="1" height="1" fill="#000000" opacity="0.01"/>'
           '<rect x="219" y="299" width="1" height="1" fill="#000000" opacity="0.01"/>')

KEEP = re.compile(r'<g class="keep-stroke[^"]*"([^>]*?)transform="([^"]*scale\(([\d.]+)\)[^"]*)"[^>]*>(.*?)</g>', re.S)


def bake(fragment):
    """Bỏ CSS vector-effect: chia stroke-width trong nhóm thu nhỏ cho tỉ lệ để nét vẫn đúng px khi nhập vào Animate."""
    def fix(m):
        k = float(m.group(3))
        inner = re.sub(r'stroke-width="([\d.]+)"', lambda s: f'stroke-width="{float(s.group(1)) / k:.3f}"', m.group(4))
        return f'<g transform="{m.group(2)}">{inner}</g>'
    frag = KEEP.sub(fix, fragment)
    return re.sub(r'<[^>]+>', lambda m: G.dedupe(m.group(0)), frag)


def svg_doc(inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{G.W}" height="{G.H}" '
            f'viewBox="0 0 {G.W} {G.H}">{inner}</svg>')


def build_data():
    data = {"generic": [{"id": k, "label": v["label"], "color": v["color"]} for k, v in MO.GENERIC.items()],
            "characters": {}}
    rigs = {}
    for key, (name, g) in G.chars.items():
        parts = G.split_parts(g)
        names = [p for p, _ in parts]
        pv = lambda p, key=key: G.pivot_of(key, p)
        hid = G.hidden_of(key) | {p for p in names if G.FOLLOW.get(p) in G.hidden_of(key)}
        motions, specific = MO.build_character(key, names, pv, G.base_of(key), G.FOLLOW, G.STATIC, hid)
        data["characters"][key] = {
            "name": name,
            "parts": [dict({"name": p, "pivot": list(pv(p))}, **({"hidden": True} if p in hid else {}))
                      for p in names],
            "motions": motions,
            "specific": specific,
        }
        rigs[key] = [(p, bake(frag)) for p, frag in parts]
    return data, rigs


COMMANDS = [
    ("Chibi - Thêm nhân vật", "chibiAddCharacter", ""),
    ("Chibi - Run rẩy", "chibiApply", "run-ray"),
    ("Chibi - Gật đầu", "chibiApply", "gat-dau"),
    ("Chibi - Lắc đầu", "chibiApply", "lac-dau"),
    ("Chibi - Giật mình", "chibiApply", "giat-minh"),
    ("Chibi - Đi bộ", "chibiApply", "di-bo"),
    ("Chibi - Động tác riêng", "chibiApply", "*rieng*"),
]


def main():
    out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "animate-plugin")
    if os.path.isdir(out):
        shutil.rmtree(out)
    lib_dir = os.path.join(out, "ChibiCharacter")
    os.makedirs(lib_dir)
    data, rigs = build_data()

    # dữ liệu cho JSFL: chỉ ký tự ASCII (\uXXXX) để không lệ thuộc bảng mã khi FLfile.read
    js = "CHIBI_DATA = " + json.dumps(data, ensure_ascii=True, separators=(",", ":")) + ";\n"
    open(os.path.join(lib_dir, "chibi_data.js"), "w").write(js)
    shutil.copy(os.path.join(HERE, "animate", "ChibiLib.jsfl"), lib_dir)
    for key, parts in rigs.items():
        d = os.path.join(lib_dir, "parts", key)
        os.makedirs(d)
        for p, frag in parts:
            open(os.path.join(d, p + ".svg"), "w").write(svg_doc(CORNERS + frag))

    # lệnh menu Commands
    cdir = os.path.join(out, "Commands")
    os.makedirs(cdir)
    for title, fn, arg in COMMANDS:
        open(os.path.join(cdir, title + ".jsfl"), "w").write(
            '// ' + title.encode("ascii", "ignore").decode() + '\n'
            'var CHIBI_BASE = fl.configURI + "Commands/ChibiCharacter";\n'
            f'fl.runScript(CHIBI_BASE + "/ChibiLib.jsfl", "{fn}", CHIBI_BASE, "{arg}");\n')

    # panel CEP
    pdir = os.path.join(out, "panel")
    shutil.copytree(os.path.join(HERE, "animate", "panel"), pdir)
    shutil.copytree(lib_dir, os.path.join(pdir, "ChibiCharacter"))

    # xem trước
    rig_svgs = {k: "".join(f'<g id="{k}--{p}">{frag}</g>' for p, frag in parts) for k, parts in rigs.items()}
    tpl = open(os.path.join(HERE, "animate", "preview_template.html")).read()
    page = tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).replace(
        "/*RIGS*/null", json.dumps(rig_svgs, ensure_ascii=False))
    open(os.path.join(out, "preview.html"), "w").write(page)

    shutil.copy(os.path.join(HERE, "animate", "install.sh"), out)
    os.chmod(os.path.join(out, "install.sh"), 0o755)
    shutil.copy(os.path.join(HERE, "animate", "HUONG-DAN.md"), out)

    n_parts = sum(len(v) for v in rigs.values())
    n_mot = sum(len(c["motions"]) for c in data["characters"].values())
    print(f"ok: {len(rigs)} nhân vật, {n_parts} bộ phận, {n_mot} chuyển động -> {out}")


if __name__ == "__main__":
    main()
