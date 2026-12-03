/*
 * ChibiLib.jsfl - thu vien plugin Adobe Animate cho nhan vat chibi "hat dau".
 *
 * Goi qua fl.runScript(<uri ChibiLib.jsfl>, "<ham>", <base>, <tham so>):
 *   chibiAddCharacter(base, key)   dung nhan vat thanh MovieClip "chibi_<key>", moi bo phan mot layer
 *   chibiApply(base, motionId)     chen chuyen dong vao timeline cua nhan vat dang chon
 *                                  motionId = "*rieng*" de chon dong tac rieng cua nhan vat
 *   chibiSelectedKey(base)         tra ve ma nhan vat dang chon (dung cho panel)
 *
 * base: thu muc chua chibi_data.js va parts/ (URI file:/// hoac duong dan he thong).
 * Viet theo cu phap ES3 (var, function) de chay duoc tren engine JSFL.
 */

var CHIBI_DATA = null;

function chibiURI(p) {
    if (p.indexOf("file:") === 0) return p;
    return FLfile.platformPathToURI(p);
}

function chibiLoad(base) {
    if (CHIBI_DATA) return CHIBI_DATA;
    var src = FLfile.read(chibiURI(base) + "/chibi_data.js");
    if (!src) {
        alert("Chibi: khong doc duoc du lieu tai " + base + "/chibi_data.js");
        return null;
    }
    eval(src); // gan CHIBI_DATA
    return CHIBI_DATA;
}

function chibiKeys(D) {
    var ks = [];
    for (var k in D.characters) ks.push(k);
    return ks;
}

/* ---------------------------------------------------------------- dung nhan vat */

function chibiAddCharacter(base, key) {
    var D = chibiLoad(base);
    if (!D) return;
    var keys = chibiKeys(D);
    if (!key) {
        key = prompt("Ma nhan vat can them:\n" + keys.join("\n"), keys[0]);
        if (!key) return;
    }
    var C = D.characters[key];
    if (!C) { alert("Chibi: khong co nhan vat '" + key + "'"); return; }

    var doc = fl.getDocumentDOM();
    if (!doc) {
        doc = fl.createDocument();
        doc.width = 440; doc.height = 600; doc.frameRate = 24;
    }
    var lib = doc.library;
    var sym = "chibi_" + key;

    if (!lib.itemExists(sym)) {
        chibiBuildSymbol(doc, base, key, C, sym);
    }
    lib.addItemToDocument({ x: doc.width / 2, y: doc.height / 2 }, sym);
    fl.trace("Chibi: da them " + C.name + " (" + sym + ")");
}

function chibiBuildSymbol(doc, base, key, C, sym) {
    var lib = doc.library;
    var folder = sym + "_bo-phan";
    if (!lib.itemExists(folder)) lib.newFolder(folder);
    lib.addNewItem("movie clip", sym);
    lib.editItem(sym);
    var tl = doc.getTimeline();
    var uriBase = chibiURI(base);

    for (var i = 0; i < C.parts.length; i++) {
        var P = C.parts[i];
        var li;
        if (i === 0) { li = 0; tl.layers[0].name = P.name; }
        else { tl.currentLayer = tl.findLayerIndex(C.parts[i - 1].name)[0]; li = tl.addNewLayer(P.name, "normal", true); }
        tl.currentLayer = li;
        tl.currentFrame = 0;
        doc.selectNone();
        doc.importFile(uriBase + "/parts/" + key + "/" + P.name + ".svg", false);

        li = tl.findLayerIndex(P.name)[0];
        var els = tl.layers[li].frames[0].elements;
        if (!els.length) { fl.trace("Chibi: bo phan rong " + P.name); continue; }
        doc.selectNone();
        doc.selection = els;
        var partSym = sym + "_" + P.name;
        doc.convertToSymbol("graphic", partSym, "top left");
        if (lib.itemExists(partSym)) lib.moveToFolder(folder, partSym);

        // Moi file bo phan co 2 diem moc vo hinh o goc (0,0) va (219,299) cua khung 220x300,
        // nen dua goc tren-trai cua vung chon ve (0,0) la khop dung toa do khung ve.
        var rc = doc.getSelectionRect();
        doc.moveSelectionBy({ x: -rc.left, y: -rc.top });

        var el = doc.selection[0];
        el.setTransformationPoint({ x: P.pivot[0], y: P.pivot[1] });
        var m = el.matrix;
        el.setPersistentData("chibi_rest", "string", [m.a, m.b, m.c, m.d, m.tx, m.ty].join(","));
        if (P.hidden) { el.colorMode = "alpha"; el.colorAlphaPercent = 0; }  // vd ban tay: chi hien khi thao tac
    }
    doc.exitEditMode();
}

/* ---------------------------------------------------------------- xac dinh nhan vat */

function chibiTarget(doc, D) {
    var tl = doc.getTimeline();
    var nm = tl.name;
    if (nm.indexOf("chibi_") === 0 && D.characters[nm.substr(6)]) {
        return { key: nm.substr(6), entered: false };
    }
    var s = doc.selection;
    if (s.length === 1 && s[0].elementType === "instance" && s[0].libraryItem) {
        var full = s[0].libraryItem.name;
        var short = full.substr(full.lastIndexOf("/") + 1);
        if (short.indexOf("chibi_") === 0 && D.characters[short.substr(6)]) {
            doc.library.editItem(full);
            return { key: short.substr(6), entered: true };
        }
    }
    return null;
}

function chibiSelectedKey(base) {
    var D = chibiLoad(base);
    var doc = fl.getDocumentDOM();
    if (!D || !doc) return "";
    var nm = doc.getTimeline().name;
    if (nm.indexOf("chibi_") === 0 && D.characters[nm.substr(6)]) return nm.substr(6);
    var s = doc.selection;
    if (s.length === 1 && s[0].elementType === "instance" && s[0].libraryItem) {
        var full = s[0].libraryItem.name;
        var short = full.substr(full.lastIndexOf("/") + 1);
        if (short.indexOf("chibi_") === 0 && D.characters[short.substr(6)]) return short.substr(6);
    }
    return "";
}

/* ---------------------------------------------------------------- tien ich timeline */

function chibiLayerIndex(tl, name) {
    var r = tl.findLayerIndex(name);
    return (r && r.length) ? r[0] : -1;
}

function chibiExtend(tl, li, lastFrame) {
    var L = tl.layers[li];
    if (L.frameCount < lastFrame + 1) {
        tl.currentLayer = li;
        tl.setSelectedLayers(li, true);
        tl.insertFrames(lastFrame + 1 - L.frameCount, false, L.frameCount - 1);
    }
}

function chibiKeyframe(tl, li, f) {
    tl.currentLayer = li;
    tl.setSelectedLayers(li, true);
    if (tl.layers[li].frames[f].startFrame !== f) tl.convertToKeyframes(f, f + 1);
    return tl.layers[li].frames[f];
}

function chibiRest(el) {
    if (el.hasPersistentData("chibi_rest")) {
        var a = String(el.getPersistentData("chibi_rest")).split(",");
        for (var i = 0; i < a.length; i++) a[i] = parseFloat(a[i]);
        if (a.length === 6) return a;
    }
    var m = el.matrix;
    return [m.a, m.b, m.c, m.d, m.tx, m.ty];
}

/* t = [dx, dy, r(do), sx, sy, alpha]; pivot tinh trong toa do khung ve (truoc rest) */
function chibiPose(el, rest, pivot, t) {
    var px = rest[0] * pivot[0] + rest[2] * pivot[1] + rest[4];
    var py = rest[1] * pivot[0] + rest[3] * pivot[1] + rest[5];
    var rad = t[2] * Math.PI / 180, co = Math.cos(rad), si = Math.sin(rad);
    var la = co * t[3], lb = si * t[3], lc = -si * t[4], ld = co * t[4];
    var ltx = px + t[0] - (la * px + lc * py);
    var lty = py + t[1] - (lb * px + ld * py);
    var m = el.matrix;
    m.a = la * rest[0] + lc * rest[1];
    m.b = lb * rest[0] + ld * rest[1];
    m.c = la * rest[2] + lc * rest[3];
    m.d = lb * rest[2] + ld * rest[3];
    m.tx = la * rest[4] + lc * rest[5] + ltx;
    m.ty = lb * rest[4] + ld * rest[5] + lty;
    el.matrix = m;
    if (t[5] < 100 || el.colorMode === "alpha") {
        el.colorMode = "alpha";
        el.colorAlphaPercent = Math.round(t[5]);
    }
}

/* ---------------------------------------------------------------- chen chuyen dong */

function chibiApply(base, motionId) {
    var D = chibiLoad(base);
    var doc = fl.getDocumentDOM();
    if (!D) return;
    if (!doc) { alert("Chibi: hay mo mot tai lieu Animate truoc."); return; }
    var T = chibiTarget(doc, D);
    if (!T) { alert("Chibi: hay chon MOT nhan vat chibi tren san khau (hoac vao ben trong symbol cua no)."); return; }
    var C = D.characters[T.key];

    if (motionId === "*rieng*") {
        if (!C.specific.length) { alert("Chibi: " + C.name + " chua co dong tac rieng."); if (T.entered) doc.exitEditMode(); return; }
        if (C.specific.length === 1) motionId = C.specific[0];
        else {
            motionId = prompt("Dong tac rieng cua " + C.name + ":\n" + C.specific.join("\n"), C.specific[0]);
            if (!motionId) { if (T.entered) doc.exitEditMode(); return; }
        }
    }
    var M = C.motions[motionId];
    if (!M) { alert("Chibi: khong co chuyen dong '" + motionId + "'"); if (T.entered) doc.exitEditMode(); return; }

    var tl = doc.getTimeline();
    var hasLabelLayer = chibiLayerIndex(tl, "nhan") >= 0;
    var start = (tl.frameCount > 1 || hasLabelLayer) ? tl.frameCount : 0;
    var last = start + M.length - 1;

    // layer nhan (frame label) o tren cung
    if (!hasLabelLayer) {
        tl.currentLayer = 0;
        tl.addNewLayer("nhan", "normal", true);
    }

    // keo dai moi layer toi het doan
    for (var i = 0; i < tl.layers.length; i++) chibiExtend(tl, i, last);

    // nhan
    var lab = chibiKeyframe(tl, chibiLayerIndex(tl, "nhan"), start);
    lab.name = motionId;
    lab.labelType = "name";

    // khung dau doan: dua MOI bo phan ve tu the nghi (tranh dinh tu the cua doan truoc)
    var moving = {};
    for (var q = 0; q < M.parts.length; q++) moving[M.parts[q]] = true;
    for (var p = 0; p < C.parts.length; p++) {
        var P = C.parts[p];
        var li = chibiLayerIndex(tl, P.name);
        if (li < 0) continue;
        var fr = chibiKeyframe(tl, li, start);
        if (!fr.elements.length) continue;
        var t0 = moving[P.name] ? M.keys[0].t[P.name] : [0, 0, 0, 1, 1, P.hidden ? 0 : 100];
        chibiPose(fr.elements[0], chibiRest(fr.elements[0]), P.pivot, t0);
    }

    // cac khung khoa con lai
    for (var k = 1; k < M.keys.length; k++) {
        var K = M.keys[k];
        var F = start + K.f;
        if (F > last) continue;
        for (var j = 0; j < C.parts.length; j++) {
            var PP = C.parts[j];
            if (!moving[PP.name]) continue;
            var lj = chibiLayerIndex(tl, PP.name);
            if (lj < 0) continue;
            var fj = chibiKeyframe(tl, lj, F);
            if (!fj.elements.length) continue;
            chibiPose(fj.elements[0], chibiRest(fj.elements[0]), PP.pivot, K.t[PP.name]);
        }
    }

    // tween hoac giu
    if (M.tween) {
        for (var b = 0; b < C.parts.length; b++) {
            if (!moving[C.parts[b].name]) continue;
            var lb = chibiLayerIndex(tl, C.parts[b].name);
            if (lb < 0) continue;
            tl.currentLayer = lb;
            tl.setSelectedLayers(lb, true);
            for (var z = 0; z < M.keys.length - 1; z++) {
                var f0 = start + M.keys[z].f;
                tl.setFrameProperty("tweenType", "motion", f0, f0 + 1);
                tl.setFrameProperty("motionTweenRotate", "auto", f0, f0 + 1);
            }
        }
    }

    tl.currentFrame = start;
    if (T.entered) doc.exitEditMode();
    fl.trace("Chibi: " + C.name + " - " + M.label + " (khung " + start + "-" + last + ", nhan '" + motionId + "')");
}
