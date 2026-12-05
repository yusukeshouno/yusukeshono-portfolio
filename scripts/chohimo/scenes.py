"""Hand-made scene tweaks applied after build_pages() regenerates anim/gen.js and the sprite sheets.

Vol 1 p3-5 (box with a rubber band): the box is one shared part kept across the three pages;
the band on top is separated from it and animated (drawn in / vibrating / stopped)."""
import json, os, re
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "public", "chohimo")


def load():
    p = os.path.join(OUT, "anim", "gen.js")
    s = open(p).read()
    m = re.search(r"const GEN=(\{.*\});", s)
    return p, s, m, json.loads(m.group(1))


def sprite(n, l):
    return np.asarray(Image.open(os.path.join(OUT, "anim", f"g{n:03d}.webp")).convert("RGBA").crop(
        (l[1], l[2], l[1] + l[3], l[2] + l[4]))).astype(float)


def red(A):
    return (A[..., 3] > 60) & (A[..., 0] > 150) & (A[..., 1] < 112) & (A[..., 0] - A[..., 1] > 70) & (A[..., 0] - A[..., 2] > 80)


def top_band(A):
    """Red pixels of the band lying across the top face (excludes the vertical part on the front side)."""
    r = red(A)
    lab, k = ndimage.label(r)
    tall = np.zeros_like(r)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        pass
    colh = np.array([np.ptp(np.where(r[:, x])[0]) + 1 if r[:, x].any() else 0 for x in range(r.shape[1])])
    horiz = r & (colh < 28)[None, :]
    return ndimage.binary_dilation(horiz, iterations=2) & (A[..., 3] > 0)


def fill_vertical(A, mask):
    """Fill mask with texture copied from a few rows above/below (non-masked, opaque)."""
    out = A.copy()
    todo = mask.copy()
    good = (A[..., 3] > 200) & ~ndimage.binary_dilation(mask, iterations=1) & ~red(A)
    for dy in (14, -14, 22, -22, 30, -30, 40, -40):
        src = np.roll(A, dy, 0)
        ok = np.roll(good, dy, 0)
        sel = todo & ok
        out[sel] = src[sel]
        todo &= ~sel
    return out


def crop(A, ox, oy):
    ys, xs = np.where(A[..., 3] > 8)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    return Image.fromarray(A[y0:y1, x0:x1].clip(0, 255).astype(np.uint8), "RGBA"), int(ox + x0), int(oy + y0)


def put(gen, n, imgs):
    p = os.path.join(OUT, "anim", f"g{n:03d}.webp")
    sheet = Image.open(p).convert("RGBA")
    W0, H0 = sheet.size
    NW = max(W0, *(q.width + 2 for q in imgs))
    NH = H0 + sum(q.height + 3 for q in imgs)
    ns = Image.new("RGBA", (NW, NH))
    ns.paste(sheet, (0, 0))
    y, pos = H0 + 1, []
    for q in imgs:
        ns.paste(q, (1, y)); pos.append((1, y)); y += q.height + 3
    gen[str(n)]["aw"], gen[str(n)]["ah"] = NW, NH
    return ns, pos


def vol1_box(gen):
    L3, L4, L5 = gen["3"]["L"], gen["4"]["L"], gen["5"]["L"]
    b3 = [l for l in L3 if l[0] == "a"][0]
    b4 = [l for l in L4 if l[0] == "a"][0]
    h4 = [l for l in L4 if l[0] == "e"][0]
    e5 = [l for l in L5 if l[0] == "e"][0]
    cap = lambda L: [l for l in L if l[0] == "c"]
    A3 = sprite(3, b3)
    m3 = top_band(A3)
    A4 = sprite(4, b4)
    m4 = top_band(A4)
    # clean box: under p3's band use p4 (band is elsewhere there); where both have band, copy nearby rows
    pink = lambda A: (A[..., 3] > 60) & (A[..., 0] - A[..., 1] > 14) & (A[..., 0] - A[..., 2] > 20) & (A[..., 0] > 110)
    side = ~((np.arange(A3.shape[1]) < 60)[None, :])           # keep the vertical band on the front-left
    mask = ndimage.binary_dilation((m3 | m4 | pink(A3) | pink(A4)) & side, iterations=4) & (A3[..., 3] > 0)
    navy = lambda A: (A[..., 3] > 200) & (A[..., :3].sum(2) < 240)
    hole = ndimage.binary_fill_holes(ndimage.binary_closing(navy(A3) | navy(A4), iterations=8))
    ys, xs = np.where(hole)
    cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    ry, rx = (ys.max() - ys.min()) / 2 + 1, (xs.max() - xs.min()) / 2 + 1
    yy, xx = np.mgrid[0:A3.shape[0], 0:A3.shape[1]]
    inside = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    box = A3.copy()
    for want, region in ((navy(A3) & ~mask, mask & inside), ((A3[..., 3] > 200) & ~navy(A3) & ~mask & ~inside, mask & ~inside)):
        todo = region.copy()
        for dy in (12, -12, 20, -20, 28, -28, 36, -36, 50, -50):
            for dx in (0, 40, -40):
                src = np.roll(np.roll(A3, dy, 0), dx, 1); ok = np.roll(np.roll(want, dy, 0), dx, 1)
                sel = todo & ok; box[sel] = src[sel]; todo &= ~sel
    box[..., 3][mask] = 255
    band3 = np.zeros_like(A3); band3[m3] = A3[m3]
    band4 = np.zeros_like(A4); band4[m4] = A4[m4]
    # p5: separate the hand (skin colour) from box+band; take the band under/around it
    E5 = sprite(5, e5)
    skin = (E5[..., 3] > 60) & (E5[..., 0] > 170) & (E5[..., 1] >= 112) & (E5[..., 1] < 175) & (E5[..., 2] > 70) & (E5[..., 2] < 150) & ~red(E5)
    lab, k = ndimage.label(skin)
    hand = lab == (1 + int(np.argmax(ndimage.sum(skin, lab, range(1, k + 1)))))
    hand = ndimage.binary_fill_holes(ndimage.binary_closing(hand, iterations=3))
    hand = ndimage.binary_dilation(hand, iterations=1) & (E5[..., 3] > 0)
    H5 = np.zeros_like(E5); H5[hand] = E5[hand]
    oy = b3[6] - e5[6]; ox = b3[5] - e5[5]
    boxreg = E5[oy:oy + b3[4], ox:ox + b3[3]]
    m5 = top_band(boxreg) & ~hand[oy:oy + b3[4], ox:ox + b3[3]]
    band5 = np.zeros_like(boxreg); band5[m5] = boxreg[m5]
    boxI, bx, by = crop(box, b3[5], b3[6])
    b3I, b3x, b3y = crop(band3, b3[5], b3[6])
    b4I, b4x, b4y = crop(band4, b4[5], b4[6])
    b5I, b5x, b5y = crop(band5, b3[5], b3[6])
    h5I, h5x, h5y = crop(H5, e5[5], e5[6])
    # vibration pivot: where the band ends are (vertical position, % of sprite height)
    a4 = np.asarray(b4I)[..., 3] > 100
    cols = np.where(a4.any(0))[0]
    ends = [np.where(a4[:, c])[0].mean() for c in list(cols[:8]) + list(cols[-8:])]
    oyp = round(float(np.mean(ends)) / b4I.height * 100, 1)
    h4I = Image.fromarray(sprite(4, h4).astype(np.uint8), "RGBA")
    sheets = {}
    ns, p = put(gen, 3, [boxI, b3I]); sheets[3] = ns
    gen["3"]["L"] = [["a", p[0][0], p[0][1], boxI.width, boxI.height, bx, by, {}, None],
                     ["w", p[1][0], p[1][1], b3I.width, b3I.height, b3x, b3y, {"m": "flow", "d": [1, 0]}, None]] + cap(L3)
    ns, p = put(gen, 4, [boxI, b4I, h4I]); sheets[4] = ns
    gen["4"]["L"] = [["a", p[0][0], p[0][1], boxI.width, boxI.height, bx, by, {}, 0],
                     ["s", p[1][0], p[1][1], b4I.width, b4I.height, b4x, b4y, {"m": "vib", "oy": oyp}, None],
                     ["e", p[2][0], p[2][1], h4I.width, h4I.height, h4[5], h4[6], {}, None]] + cap(L4)
    ns, p = put(gen, 5, [boxI, b5I, h5I]); sheets[5] = ns
    gen["5"]["L"] = [["a", p[0][0], p[0][1], boxI.width, boxI.height, bx, by, {}, 0],
                     ["s", p[1][0], p[1][1], b5I.width, b5I.height, b5x, b5y, {"m": "none"}, None],
                     ["e", p[2][0], p[2][1], h5I.width, h5I.height, h5x, h5y, {}, None]] + cap(L5)
    return sheets


def center(l):
    return [round(l[5] + l[3] / 2, 1), round(l[6] + l[4] / 2, 1)]


def split_quarks(gen, n):
    """Separate the quarks drawn on the big red circle so they can appear after the zoom."""
    L = gen[str(n)]["L"]
    i = max(range(len(L)), key=lambda k: L[k][3] * L[k][4] if L[k][0] != "c" else -1)
    l = L[i]
    A = sprite(n, l)
    redm = (A[..., 3] > 200) & (A[..., 0] > 150) & (A[..., 1] < 120)
    disk = ndimage.binary_fill_holes(ndimage.binary_closing(redm, iterations=4))
    other = disk & ~redm & (A[..., 3] > 100)
    other = ndimage.binary_opening(other, iterations=1)
    lab, k = ndimage.label(other)
    keep = [j + 1 for j, sz in enumerate(ndimage.sum(other, lab, range(1, k + 1))) if sz > 60]
    q = ndimage.binary_dilation(np.isin(lab, keep), iterations=3) & disk
    base = A.copy()
    todo = q.copy()
    for dx, dy in ((70, 0), (-70, 0), (0, 70), (0, -70), (110, 40), (-110, -40)):
        src = np.roll(np.roll(A, dy, 0), dx, 1); ok = np.roll(np.roll(redm & ~q, dy, 0), dx, 1)
        sel = todo & ok; base[sel] = src[sel]; todo &= ~sel
    Q = np.zeros_like(A); Q[q] = A[q]
    bI = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGBA")
    qI, qx, qy = crop(Q, l[5], l[6])
    ns, pos = put(gen, n, [bI, qI])
    L[i] = ["a", pos[0][0], pos[0][1], bI.width, bI.height, l[5], l[6], {"zk": 1}, None]
    L.insert(i + 1, ["a", pos[1][0], pos[1][1], qI.width, qI.height, qx, qy, {}, None])
    return {n: ns}


def fingertip(gen, n):
    l = [x for x in gen[str(n)]["L"] if x[0] != "c"][0]
    a = sprite(n, l)[..., 3] > 128
    ys, xs = np.where(a)
    k = np.argmax(ys - xs)
    return [float(l[5] + xs[k]), float(l[6] + ys[k])]


def part_px(gen, n, color):
    """Centre and width of the pixels of one colour on a page (for picking a sub-part to zoom into)."""
    l = [x for x in gen[str(n)]["L"] if x[0] != "c"][0]
    A = sprite(n, l)
    m = (A[..., 3] > 150) & color(A)
    lab, k = ndimage.label(m)
    sz = ndimage.sum(m, lab, range(1, k + 1))
    best = None
    for j, o in enumerate(ndimage.find_objects(lab)):
        if sz[j] < 200:
            continue
        cx = (o[1].start + o[1].stop) / 2
        if best is None or cx < best[0]:
            best = (cx, (o[0].start + o[0].stop) / 2, o[1].stop - o[1].start)
    return [float(l[5] + best[0]), float(l[6] + best[1])], best[2]


def zooms(gen):
    """Page turns that zoom into part of the previous picture (forward only)."""
    main = lambda n: [x for x in gen[str(n)]["L"] if x[0] != "c"]
    yellow = lambda A: (A[..., 0] > 190) & (A[..., 1] > 140) & (A[..., 2] < 120)
    Z = {}
    Z[7] = dict(p=fingertip(gen, 6), q=[546.5, 400.0], s=7.0)
    m7 = main(7)[0]; m8 = main(8)[0]
    Z[8] = dict(p=center(m7), q=center(m8), s=round(m8[3] / m7[3], 2))
    yp, yw = part_px(gen, 8, yellow); m9 = main(9)[0]
    Z[9] = dict(p=yp, q=center(m9), s=round(m9[3] / yw, 2))
    m10 = main(10)[0]
    Z[10] = dict(p=center(m9), q=center(m10), s=round(m10[3] / m9[3], 2))
    pr19 = min(main(19), key=lambda l: l[3]); m20 = main(20)[0]
    Z[20] = dict(p=center(pr19), q=center(m20), s=round(m20[3] / pr19[3], 2))
    m21 = max(main(21), key=lambda l: l[3] * l[4])
    Z[21] = dict(p=center(m20), q=center(m21), s=round(m21[3] / m20[3], 2))
    m93 = main(93)[0]; m94 = main(94)[0]
    Z[94] = dict(p=center(m93), q=center(m94), s=round(m94[3] / m93[3], 2))
    for n, z in Z.items():
        gen[str(n)]["zoom"] = {k: ([round(v, 1) for v in val] if isinstance(val, list) else val) for k, val in z.items()}
        for l in gen[str(n)]["L"]:
            if l[0] != "c" and n != 21:
                l[7] = dict(l[7], zk=1)
    print("zooms", {n: (z["s"]) for n, z in Z.items()})


def apply():
    p, s, m, gen = load()
    sheets = {}
    sheets.update(vol1_box(gen))
    sheets.update(split_quarks(gen, 21))
    zooms(gen)
    out = s[:m.start(1)] + json.dumps(gen, separators=(",", ":"), default=int) + s[m.end(1):]
    for n, ns in sheets.items():
        ns.save(os.path.join(OUT, "anim", f"g{n:03d}.webp"), lossless=True)
    open(p, "w").write(out)
    print("scenes applied:", sorted(sheets))


if __name__ == "__main__":
    apply()
