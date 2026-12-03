#!/usr/bin/env python3
"""Kiểm tra một nhân vật đã "xong" chưa: có rig (bộ phận + pivot) và có hình thái riêng hợp lệ.

Dùng:
  python3 check_character.py 09-na-tra                 kiểm tra một nhân vật
  python3 check_character.py --all                      kiểm tra mọi nhân vật
  python3 check_character.py 09-na-tra --strips <thư-mục>
        kiểm tra, rồi chụp dải khung khoá của mọi hình thái (chung + riêng) thành PNG để xem lại

Thoát với mã 1 nếu có LỖI. CẢNH BÁO thì vẫn qua, nhưng nên xem lại.
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_characters as G   # noqa: E402
import motions as MO         # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
GROUPS = {"@upper", "@all"}


def check(key):
    err, warn = [], []
    if key not in G.chars:
        return [f"không có nhân vật '{key}' trong gen_characters.py"], warn
    name, g = G.chars[key]
    parts = G.split_parts(g)
    names = [p for p, _ in parts]

    # 1. rig
    if "chung" in names:
        err.append("có phần tử nằm trước nhãn P(...) đầu tiên: mọi phần tử phải thuộc một bộ phận")
    dup = {p for p in names if names.count(p) > 1}
    if dup:
        err.append(f"bộ phận bị lặp (mỗi bộ phận phải là một đoạn liền): {sorted(dup)}")
    for req in ("dau", "than"):
        if req not in names:
            err.append(f"thiếu bộ phận bắt buộc '{req}'")
    if "chan-trai" not in names or "chan-phai" not in names:
        warn.append("không có chan-trai/chan-phai: động tác Đi bộ sẽ chỉ nhún người (được nếu nhân vật ngồi/bay)")
    legacy = key in G.LEGACY_FRONT
    hidden = G.hidden_of(key)
    for h in hidden - set(names):
        err.append(f"RIG hidden có '{h}' nhưng nhân vật không có bộ phận này")
    if legacy:
        if "tay" not in names:
            warn.append("không có bộ phận 'tay': Giật mình sẽ không giơ tay")
    else:
        # quy tắc góc 3/4: không cánh tay, bàn tay chỉ hiện khi thao tác, không miệng, 6 biểu cảm
        if "tay-ao" in names:
            err.append("có bộ phận 'tay-ao' (cánh tay): nhân vật mới không vẽ cánh tay, chỉ bàn tay tròn")
        if "tay" in names and "tay" not in hidden and "do-vat" not in names:
            err.append("bàn tay hiện sẵn mà không cầm đồ vật: thêm 'tay' vào RIG hidden để nó chỉ hiện khi thao tác")
        if "tay" in hidden and not any(
                "a" in tr for m in MO.SPECIFIC.get(key, {}).values() for _, tgt in m.get("keys", [])
                for t, tr in tgt.items() if t == "tay"):
            warn.append("'tay' ẩn khi nghỉ nhưng không hình thái riêng nào cho nó hiện (đặt \"tay\": {\"a\": 100})")
        if G.is_humanoid(key):
            if key not in G.FACES or "mat" not in names:
                err.append("nhân vật dáng người phải vẽ mặt bằng face_part() (bộ phận 'mat', góc 3/4, đủ 6 biểu cảm)")
            else:
                name_, g_ = G.chars[key]
                for ex in G.EXPRESSIONS:
                    if ex != "binh-thuong" and G.with_expression(key, g_, ex) == g_:
                        err.append(f"biểu cảm '{ex}' không thay được mặt (mặt bị sửa tay sau face_part?)")
    for p in names:
        try:
            G.pivot_of(key, p)
        except KeyError as e:
            err.append(str(e))

    # 2. hình thái riêng
    spec = MO.SPECIFIC.get(key, {})
    if not spec:
        err.append("chưa có hình thái riêng nào trong motions.SPECIFIC (cần ít nhất 1, nên 2)")
    elif len(spec) == 1:
        warn.append("mới có 1 hình thái riêng; nên có 2 (một gắn với đồ vật/dấu hiệu, một gắn với tính cách)")
    for mid, m in spec.items():
        tag = f"[{mid}]"
        if mid in MO.GENERIC:
            err.append(f"{tag} trùng mã với hình thái chung")
        for f_ in ("label", "tween", "length", "keys"):
            if f_ not in m:
                err.append(f"{tag} thiếu trường '{f_}'")
        if any(f_ not in m for f_ in ("tween", "length", "keys")):
            continue
        fs = [f for f, _ in m["keys"]]
        if not fs or fs[0] != 0:
            err.append(f"{tag} khoá đầu tiên phải ở khung 0")
        if fs != sorted(set(fs)):
            err.append(f"{tag} khung khoá phải tăng dần, không trùng: {fs}")
        if fs and fs[-1] >= m["length"]:
            err.append(f"{tag} khoá cuối ({fs[-1]}) phải nhỏ hơn length ({m['length']})")
        for f, tgt in m["keys"]:
            for t, tr in tgt.items():
                if t not in GROUPS and t not in names:
                    err.append(f"{tag} khung {f}: bộ phận '{t}' không tồn tại (có: {', '.join(names)})")
                bad = set(tr) - {"dx", "dy", "r", "sx", "sy", "a"}
                if bad:
                    err.append(f"{tag} khung {f}: thuộc tính lạ {sorted(bad)}")
                if t != "do-vat" and abs(tr.get("r", 0)) > 15:
                    warn.append(f"{tag} khung {f}: '{t}' xoay {tr['r']}° (nên ≤ 12–15°, chibi chỉ cần cử động nhỏ)")
                if max(abs(tr.get("dx", 0)), abs(tr.get("dy", 0))) > 20:
                    warn.append(f"{tag} khung {f}: '{t}' dịch quá 20px")
                for s in ("sx", "sy"):
                    if s in tr and not (0.85 <= tr[s] <= 1.15):
                        warn.append(f"{tag} khung {f}: '{t}' {s}={tr[s]} ngoài khoảng 0.85–1.15")
        if m["tween"]:
            for (f0, a), (f1, b) in zip(m["keys"], m["keys"][1:]):
                for t in set(a) | set(b):
                    ra, rb = a.get(t, {}).get("r", 0), b.get(t, {}).get("r", 0)
                    if abs(rb - ra) > 90:
                        err.append(f"{tag} khung {f0}→{f1}: '{t}' xoay {rb - ra}° giữa 2 khoá tween (tối đa 90°, nên 60°)")
        hid = hidden | {p for p in names if G.FOLLOW.get(p) in hidden}
        res = MO.resolve(m, names, lambda p: G.pivot_of(key, p), G.base_of(key), G.FOLLOW, G.STATIC, hid)
        if not res["parts"]:
            err.append(f"{tag} không làm bộ phận nào cử động")
    return err, warn


def strips(key, outdir):
    os.makedirs(outdir, exist_ok=True)
    plug = tempfile.mkdtemp(prefix="chibi-plugin-")
    subprocess.run([sys.executable, os.path.join(HERE, "build_animate_plugin.py"), plug], check=True,
                   stdout=subprocess.DEVNULL)
    ids = list(MO.GENERIC) + list(MO.SPECIFIC.get(key, {}))
    out = []
    for mid in ids:
        png = os.path.join(outdir, f"{key}_{mid}.png")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1500,420",
                        "--virtual-time-budget=2000", f"--screenshot={png}",
                        f"file://{plug}/preview.html?strip={key}:{mid}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        out.append(png)
    if key in G.FACES:   # sheet 6 biểu cảm
        svg = os.path.join(outdir, f"{key}_bieu-cam.svg")
        open(svg, "w").write(G.expression_sheet(key))
        png = svg[:-4] + ".png"
        n = len(G.EXPRESSIONS)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                        f"--window-size={G.W * n},{G.H + 34}", "--default-background-color=ffffffff",
                        f"--screenshot={png}", f"file://{svg}"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        out.append(png)
    return out


def main(argv):
    outdir = None
    if "--strips" in argv:
        i = argv.index("--strips")
        outdir = argv[i + 1] if i + 1 < len(argv) else "strips"
        argv = argv[:i] + argv[i + 2:]
    keys = list(G.chars) if "--all" in argv else [a for a in argv if not a.startswith("--")]
    if not keys:
        sys.exit(__doc__)
    failed = False
    for k in keys:
        err, warn = check(k)
        status = "LỖI" if err else "OK"
        n = len(MO.SPECIFIC.get(k, {}))
        print(f"{k}: {status} · {n} hình thái riêng" + (f" ({', '.join(MO.SPECIFIC[k])})" if n else ""))
        for e in err:
            print("   LỖI      " + e)
        for w in warn:
            print("   CẢNH BÁO " + w)
        failed |= bool(err)
    if outdir and not failed:
        for k in keys:
            for p in strips(k, outdir):
                print("   dải khung:", p)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
