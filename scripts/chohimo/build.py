"""Build the animated web picture book for ちょうひもりろんの えほん (public/chohimo/).

    python3 scripts/chohimo/build.py path/to/Chohimo.pdf      # pages, animation data, PDFs, index.html
    python3 scripts/chohimo/build.py --html                    # only regenerate index.html

Each page image is split automatically into parts (anything that differs from the flat background),
plus the caption block. Parts that appear unchanged (or merely moved) on the next page are linked, so the
reader keeps them on screen (sliding them to their new place) instead of drawing them again.
The reader page itself is generated from public/neutrino/index.html so both books share one engine.
Requires: pdfimages (poppler), numpy, scipy, pillow.
"""
import glob, hashlib, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "public")
OUT = os.path.join(ROOT, "chohimo")
VOLS = [  # (first page, title)
    (1, "ひもが ふるえる"), (15, "でんしも ひかりも"), (25, "ひもの おんがく"), (37, "わっかの ひもと じゅうりょく"),
    (55, "てんだと ぶつかる"), (73, "まるまった ほうこう"), (91, "かたちが つぶを きめる"), (108, "かべに くっつく ひも"),
    (126, "ブラックホールって なに？"), (144, "ブラックホールを かぞえる"), (161, "ふちと うちがわ"),
    (179, "はなれていても つながる"), (197, "つながりが くうかんを あむ"), (214, "わかっていること、まだ わからないこと"),
    (230, "さいごの ピース")]
TOTAL = 241
W = 1093  # animation coordinate space (same as the neutrino reader)


def vol_ranges():
    r = []
    for i, (s, t) in enumerate(VOLS):
        e = VOLS[i + 1][0] - 1 if i + 1 < len(VOLS) else TOTAL
        r.append((s, e, t))
    return r


def static_pages():
    st = set()
    for s, e, _ in vol_ranges():
        st |= {s, s + 1, e - 1, e}  # cover, title page, notes for grown-ups, back cover
    return st


# ---------------------------------------------------------------- segmentation
def segment(img):
    """img: RGB uint8 array (W x W). Returns bg colour, caption box (or None), list of parts."""
    a = img.astype(int)
    border = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    bg = np.median(border, 0)
    mask = np.abs(a - bg).sum(2) > 20
    # caption: text lines in the lower band starting near the left margin
    cap = None
    y0b, y1b = int(W * .69), int(W * .97)
    rows = np.where(mask[y0b:y1b].any(1))[0]
    if len(rows):
        groups, s, p = [], rows[0], rows[0]
        for r in rows[1:]:
            if r - p > 8:
                groups.append((s, p)); s = r
            p = r
        groups.append((s, p))
        lines = []
        for s, e in groups:
            cols = np.where(mask[y0b + s:y0b + e + 1].any(0))[0]
            if cols[0] < W * .13 and (e - s) < W * .075:
                lines.append((y0b + s, y0b + e + 1, int(cols[0]), int(cols[-1]) + 1))
        if lines:
            cap = (min(l[2] for l in lines) - 4, min(l[0] for l in lines) - 4, max(l[3] for l in lines) + 4, max(l[1] for l in lines) + 4)
    art = mask.copy()
    if cap:
        x0, y0, x1, y1 = cap
        art[y0:y1, x0:x1] = False
    return bg, cap, art


def components(img, art):
    lab, k = ndimage.label(ndimage.binary_dilation(art, iterations=3))
    it = 3
    while k > 70:  # very busy page: merge nearby bits
        it += 6
        lab, k = ndimage.label(ndimage.binary_dilation(art, iterations=it))
    parts = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        reg = (lab[sl] == i + 1)
        m = ndimage.binary_dilation(art[sl] & reg, iterations=1) & reg
        if m.sum() < 10:
            continue
        ys, xs = np.where(m)
        y0, y1, x0, x1 = sl[0].start + ys.min(), sl[0].start + ys.max() + 1, sl[1].start + xs.min(), sl[1].start + xs.max() + 1
        mm = np.zeros((y1 - y0, x1 - x0), bool)
        mm[ys - (y0 - sl[0].start), xs - (x0 - sl[1].start)] = True
        rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        rgba[..., :3] = img[y0:y1, x0:x1]
        rgba[..., 3] = mm * 255
        core = (art[y0:y1, x0:x1] & mm)
        parts.append(dict(x=int(x0), y=int(y0), w=int(x1 - x0), h=int(y1 - y0), rgba=rgba, mask=mm, core=core))
    return parts


def find_motifs(prev_parts, img, art):
    """Find previous-page parts that appear again (same drawing, same or new place) on this page.
    Returns list of (prev index, x, y) and the art mask with those pixels removed."""
    from scipy.signal import fftconvolve
    rem = art.copy()
    found = []
    order = sorted(range(len(prev_parts)), key=lambda j: -prev_parts[j]["mask"].sum())
    a = img.astype(int)
    for j in order:
        q = prev_parts[j]
        m = q["core"]
        area = int(m.sum())
        if area < 12 or q["h"] > W or q["w"] > W:
            continue
        corr = fftconvolve(rem.astype(np.float32), m[::-1, ::-1].astype(np.float32), mode="valid")
        ys, xs = np.where(corr >= .97 * area - .5)
        if not len(ys):
            continue
        order2 = np.argsort(np.abs(ys - q["y"]) + np.abs(xs - q["x"]))
        for t in order2[:40]:
            y, x = int(ys[t]), int(xs[t])
            if abs(y - q["y"]) + abs(x - q["x"]) > 500:
                break
            win = a[y:y + q["h"], x:x + q["w"]]
            diff = np.abs(win - q["rgba"][..., :3].astype(int)).sum(2)
            inner = ndimage.binary_erosion(m, iterations=2)
            if not inner.any():
                inner = m
            if (diff[inner] > 45).mean() > .01:
                continue
            found.append((j, x, y))
            # claim only what really is the old drawing; anything new inside it stays to be drawn on top
            newstuff = art[y:y + q["h"], x:x + q["w"]] & ((q["rgba"][..., 3] == 0) | (diff > 45))
            claim = ndimage.binary_dilation(m, iterations=2) & ~ndimage.binary_dilation(newstuff, iterations=1)
            region = np.zeros_like(rem)
            region[y:y + q["h"], x:x + q["w"]] = claim
            rem &= ~region
            break
    return found, rem


def classify(p):
    w, h, x, y = p["w"], p["h"], p["x"], p["y"]
    meta = {}
    f = ndimage.binary_fill_holes(p["mask"])
    yy, xx = np.mgrid[0:h, 0:w]
    el = ((xx + .5 - w / 2) / (w / 2)) ** 2 + ((yy + .5 - h / 2) / (h / 2)) ** 2 <= 1
    iou = (f & el).sum() / max(1, (f | el).sum())
    if iou > .8 and .8 < w / h < 1.25:
        meta["r"] = 1
    if x <= 2 or y <= 2 or x + w >= W - 2 or y + h >= W - 2:
        k = "e"
    elif w > 5 * h and h < 45:
        k = "w"
    elif h > 5 * w and w < 45:
        k = "v"
    elif w * h < 3000:
        k = "s"
    else:
        k = "a"
    return k, meta


def thumb(p):
    return np.asarray(Image.fromarray(p["rgba"]).resize((24, 24), Image.BILINEAR)).astype(float)


def match(prev, cur):
    """For each current part, index of the same-looking part on the previous page (or None)."""
    used, keys = set(), []
    for c in cur:
        best = None
        for j, q in enumerate(prev):
            if j in used or abs(q["w"] - c["w"]) > max(3, .06 * c["w"]) or abs(q["h"] - c["h"]) > max(3, .06 * c["h"]):
                continue
            d = np.abs(thumb(q) - thumb(c)).mean()
            dist = abs(q["x"] - c["x"]) + abs(q["y"] - c["y"])
            if d >= 14:
                continue
            # pixel check: the two parts must really be the same drawing (not just similar)
            h, w = min(q["h"], c["h"]), min(q["w"], c["w"])
            qa, ca = q["mask"][:h, :w], c["mask"][:h, :w]
            if (qa ^ ca).sum() > .03 * max(1, (qa | ca).sum()):
                continue
            if best is None or (dist, d) < best[0]:
                best = ((dist, d), j)
        if best:
            used.add(best[1]); keys.append(best[1])
        else:
            keys.append(None)
    return keys


def pack(images):
    """Shelf-pack RGBA images; returns sheet and positions."""
    SW = 1100
    x = y = sh = 0
    pos = []
    for im in images:
        w, h = im.size
        if x + w + 1 > SW:
            x, y, sh = 0, y + sh + 2, 0
        pos.append((x + 1, y + 1)); x += w + 2; sh = max(sh, h)
    sheet = Image.new("RGBA", (SW, max(1, y + sh + 2)))
    for im, (px, py) in zip(images, pos):
        sheet.paste(im, (px, py))
    return sheet, pos


def build_pages(pdf):
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "anim"), exist_ok=True)
    tmp = tempfile.mkdtemp()
    subprocess.run(["pdfimages", "-png", pdf, os.path.join(tmp, "p")], check=True)
    files = sorted(glob.glob(os.path.join(tmp, "p-*.png")))
    assert len(files) == TOTAL, len(files)
    static, gen, bgs, prev = static_pages(), {}, [], None
    vol_of = {n: i for i, (s, e, _) in enumerate(vol_ranges()) for n in range(s, e + 1)}
    for n, f in enumerate(files, 1):
        im = Image.open(f).convert("RGB")
        im.resize((1080, 1080), Image.LANCZOS).save(os.path.join(OUT, "img", f"p{n:03d}.webp"), quality=88, method=6)
        arr = np.asarray(im.resize((W, W), Image.LANCZOS))
        bgs.append("%02x%02x%02x" % tuple(int(v) for v in arr[8, 8]))
        if n in static:
            prev = None
            continue
        bg, cap, art = segment(arr)
        kept, keys = [], []
        if prev and vol_of[n] == vol_of[n - 1]:
            found, art = find_motifs(prev["parts"], arr, art)
            for j, x, y in sorted(found, key=lambda f: f[0]):
                q = dict(prev["parts"][j]); q["x"], q["y"] = x, y
                kept.append(q); keys.append(j)
        new = components(arr, art)
        parts = kept + new
        keys = keys + [None] * len(new)
        imgs = [Image.fromarray(p["rgba"], "RGBA") for p in parts]
        capimg = None
        if cap:
            x0, y0, x1, y1 = cap
            c = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
            c[..., :3] = arr[y0:y1, x0:x1]
            c[..., 3] = (np.abs(arr[y0:y1, x0:x1].astype(int) - bg).sum(2) > 20) * 255
            c[..., 3] = ndimage.binary_dilation(c[..., 3] > 0, iterations=1) * 255
            capimg = Image.fromarray(c, "RGBA")
        sheet, pos = pack(imgs + ([capimg] if capimg else []))
        sheet.save(os.path.join(OUT, "anim", f"g{n:03d}.webp"), quality=92, method=6)
        L = []
        for p, (px, py), key in zip(parts, pos, keys):
            k, meta = classify(p)
            if key is not None:
                q = prev["parts"][key]
                if abs(q["x"] - p["x"]) + abs(q["y"] - p["y"]) > 2:
                    meta["tr"] = 1100
            L.append([k, px, py, p["w"], p["h"], p["x"], p["y"], meta, prev["idx"][key] if key is not None else None])
        if capimg:
            px, py = pos[-1]
            L.append(["c", px, py, capimg.width, capimg.height, cap[0], cap[1], {"w": capimg.width}, None])
        gen[str(n)] = {"aw": sheet.width, "ah": sheet.height, "L": L, "dw": 4500 if cap else 3500}
        prev = {"parts": parts, "idx": list(range(len(parts)))}
        print(n, len(parts), "parts", sum(1 for x in keys if x is not None), "kept", "caption" if cap else "", flush=True)
    with open(os.path.join(OUT, "anim", "gen.js"), "w") as fh:
        fh.write("const GEN=" + json.dumps(gen, separators=(",", ":"), default=int) + ";\n")
    json.dump(bgs, open(os.path.join(HERE, "bg.json"), "w"))
    # PDFs
    os.makedirs(os.path.join(OUT, "pdf"), exist_ok=True)
    pages = [Image.open(f).convert("RGB").resize((1080, 1080), Image.LANCZOS) for f in files]
    for i, (s, e, t) in enumerate(vol_ranges(), 1):
        pages[s - 1].save(os.path.join(OUT, "pdf", f"chohimo-vol{i:02d}.pdf"), save_all=True, append_images=pages[s:e],
                          resolution=144, quality=88, title=f"ちょうひもりろんの えほん {i} {t}")
    pages[0].save(os.path.join(OUT, "pdf", "chohimo-all.pdf"), save_all=True, append_images=pages[1:], resolution=144,
                  quality=88, title="ちょうひもりろんの えほん 全15巻")


# ---------------------------------------------------------------- live text
def build_text():
    """Write anim/txt.js (text drawn by the browser) and img/t/ (static pages with the printed text removed).
    layout.json = per-line font size/position/weight fitted in a browser (see scripts/neutrino-en/layout.html method)."""
    from PIL import ImageDraw
    lay = json.load(open(os.path.join(HERE, "layout.json")))
    lines = json.load(open(os.path.join(HERE, "lines.json")))
    gen = json.loads(re.search(r"const GEN=(\{.*\});", open(os.path.join(OUT, "anim", "gen.js")).read()).group(1))
    txt = {}
    for n, v in lay.items():
        txt[n] = {"c": v["col"], **({"cap": 1} if n in gen else {}),
                  "i": [[i["t"], i["x"], i["y"], i["s"], i["w"], i["tl"]] for i in v["items"]]}
    with open(os.path.join(OUT, "anim", "txt.js"), "w") as fh:
        fh.write("const TXT=" + json.dumps(txt, ensure_ascii=False, separators=(",", ":")) + ";\n")
    os.makedirs(os.path.join(OUT, "img", "t"), exist_ok=True)
    for n, v in lines.items():
        if n in gen:
            continue
        im = Image.open(os.path.join(OUT, "img", f"p{int(n):03d}.webp")).convert("RGB")
        d = ImageDraw.Draw(im)
        for l in v["lines"]:
            d.rectangle((l["x0"] - 6, l["y0"] - 6, l["x1"] + 6, l["y1"] + 6), fill=v["bg"])
        im.save(os.path.join(OUT, "img", "t", f"p{int(n):03d}.webp"), quality=92, method=6)


# ---------------------------------------------------------------- reader page
def build_html():
    s = open(os.path.join(ROOT, "neutrino", "index.html")).read()
    bgs = json.load(open(os.path.join(HERE, "bg.json")))
    h = hashlib.md5()
    for f in sorted(glob.glob(os.path.join(OUT, "anim", "*"))):
        h.update(open(f, "rb").read())
    ver = h.hexdigest()[:10]
    allmb = round(os.path.getsize(os.path.join(OUT, "pdf", "chohimo-all.pdf")) / 1e6)
    V = ",\n".join(f' {{s:{st},t:"{t}", th:"", c:"X", d:""}}' for st, _, t in vol_ranges())
    title = "ちょうひもりろんの えほん　全15巻"
    def sub(pat, rep, flags=0):
        nonlocal s
        s2, n = re.subn(pat, lambda m: rep, s, flags=flags)
        assert n >= 1, pat
        s = s2
    sub(r"<title>.*?</title>", f"<title>{title}</title>")
    sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="ひも理論（ちょうひも理論）を、ふるえる ひもの絵で たどる 全15巻・241ページの絵本。">')
    sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">')
    sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="ふるえる ひもの絵で たどる、全15巻・241ページの絵本。">')
    sub(r'<link rel="alternate" hreflang="ja"[^\n]*\n<link rel="alternate" hreflang="en"[^\n]*\n', "")
    og = os.path.join(OUT, "img", "og.jpg")
    cover = Image.open(os.path.join(OUT, "img", "p001.webp")).convert("RGB").resize((630, 630), Image.LANCZOS)
    canvas = Image.new("RGB", (1200, 630), cover.getpixel((5, 5)))
    canvas.paste(cover, (285, 0))
    canvas.save(og, quality=88)
    sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://yusukeshono.com/chohimo/">')
    sub(r'<meta property="og:site_name" content="[^"]*">', '<meta property="og:site_name" content="ちょうひもりろんの えほん">')
    sub(r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="https://yusukeshono.com/chohimo/img/og.jpg">')
    sub(r'<meta name="twitter:image" content="[^"]*">', '<meta name="twitter:image" content="https://yusukeshono.com/chohimo/img/og.jpg">')
    sub(r"<h1><small>.*?</h1>", "<h1><small>ちょうひもりろんの</small>えほん　全15巻</h1>")
    sub(r'<p class="lead">.*?</p>', '<p class="lead">ひも理論（ちょうひも理論）の絵本です。<br>ふるえる ちいさな ひもから、つぶ・ひかり・じゅうりょく・ブラックホール・くうかんまで、全15巻で描いています。</p>')
    sub(r'<div class="btns"><a class="btn primary" href="pdf/neutrino-all.pdf" download>.*?</div>',
        f'<div class="btns"><a class="btn primary" href="pdf/chohimo-all.pdf" download>全15巻をPDFでダウンロード（{allmb}MB）</a></div>')
    sub(r"<footer>\s*<div class=\"wrap\">.*?</div>", f'<footer>\n  <div class="wrap">{title}</div>', re.S)
    sub(r'anim/txt.js\?v=[0-9a-z]*', f"anim/txt.js?v={ver}")
    sub(r"const CAPGLYPH=new Set\(\[[^\]]*\]\);", "const CAPGLYPH=new Set([]);")
    sub(r'const ASSET_V="[^"]*";', f'const ASSET_V="{ver}";')
    sub(r'anim/gen.js\?v=[0-9a-z]*', f"anim/gen.js?v={ver}")
    sub(r"const TOTAL=\d+;", f"const TOTAL={TOTAL};")
    sub(r"const V=\[\n.*?\n\];", "const V=[\n" + V + "\n];", re.S)
    sub(r"const SCENES=\{.*?\n\};", "const SCENES={};", re.S)
    sub(r"const W=1093,AN=\{[^}]*\};", "const W=1093,AN={};")
    sub(r"const D1=\{[^}]*\}", "const D1={}")
    sub(r"const AUD=new Set\(\[[^\]]*\]\);", "const AUD=new Set([]);")
    sub(r'const BG="[0-9a-f]+"', 'const BG="' + "".join(bgs) + '"')
    sub(r"pdf/\$\{LP\}neutrino-vol", "pdf/${LP}chohimo-vol")
    sub(r"</style>", ".rdbtn,[data-read]{display:none!important}\n</style>")
    sub(r'"ぜんぶ よみおわったね"', '"ぜんぶ よみおわったね"')
    open(os.path.join(OUT, "index.html"), "w").write(s)
    print("wrote chohimo/index.html", ver)


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] != "--html":
        build_pages(sys.argv[1])
        sys.path.insert(0, HERE)
        import scenes
        scenes.apply()
    build_text()
    build_html()
