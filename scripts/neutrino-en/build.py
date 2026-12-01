"""Build the English edition of the Neutrino picture books.

Writes public/neutrino/anim/en.js (text layout + titles) and public/neutrino/en/index.html,
which is generated from the Japanese public/neutrino/index.html so both share one source.
Run after any change to index.html:   python3 scripts/neutrino-en/build.py

layout.json comes from layout.html (browser text measurement with Noto Sans JP); regenerate it
when content.py changes (see README note in this folder's commit history).
"""
import html, json, os, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "public", "neutrino")
C = runpy.run_path(os.path.join(HERE, "content.py"))
LAY = json.load(open(os.path.join(HERE, "layout.json")))

en = {"vols": C["VOLS"], "cap": LAY["encap"]}
with open(os.path.join(ROOT, "anim", "en.js"), "w") as f:
    f.write("const TXT=" + json.dumps(LAY["out"], ensure_ascii=False, separators=(",", ":")) + ";\n")
    f.write("const EN=" + json.dumps(en, ensure_ascii=False, separators=(",", ":")) + ";\n")

S = C["SITE"]
# Cache-busting version for animation data, sprites and text (changes whenever any of them change)
import hashlib, glob, re
h = hashlib.md5()
for f in sorted(glob.glob(os.path.join(ROOT, "anim", "*"))):
    h.update(open(f, "rb").read())
ver = h.hexdigest()[:10]
ja = open(os.path.join(ROOT, "index.html")).read()
ja2 = re.sub(r'const ASSET_V="[0-9a-z]*";', f'const ASSET_V="{ver}";', ja)
ja2 = re.sub(r'(anim/(?:gen|txt)\.js)\?v=[0-9a-z]*', rf'\1?v={ver}', ja2)
if ja2 != ja:
    open(os.path.join(ROOT, "index.html"), "w").write(ja2)
s = ja2
pdf_mb = round(os.path.getsize(os.path.join(ROOT, "pdf", "en", "neutrino-all.pdf")) / 1e6) if os.path.exists(
    os.path.join(ROOT, "pdf", "en", "neutrino-all.pdf")) else 10
e = html.escape
R = [
    ('<html lang="ja">', '<html lang="en">'),
    ('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">'),
    ('<title>ニュートリノのえほん　全10巻</title>', f'<title>{e(S["title"])}</title>'),
    ('<meta name="description" content="太陽の中心で生まれた小さな粒、ニュートリノ。手のひらを通り抜けるその旅を追いかける、全10巻・176ページの絵本。">',
     f'<meta name="description" content="{e(S["desc"])}">'),
    ('<meta property="og:title" content="ニュートリノのえほん　全10巻">', f'<meta property="og:title" content="{e(S["title"])}">'),
    ('<meta property="og:description" content="太陽の中心で生まれた小さな粒の旅を追いかける、全10巻・176ページの絵本。">',
     f'<meta property="og:description" content="{e(S["desc"])}">'),
    ('<meta property="og:url" content="https://yusukeshono.com/neutrino/">', '<meta property="og:url" content="https://yusukeshono.com/neutrino/en/">'),
    ('<meta property="og:site_name" content="ニュートリノのえほん">', '<meta property="og:site_name" content="Neutrino Picture Books">'),
    ('<meta property="og:image" content="https://yusukeshono.com/neutrino/img/og.jpg">', '<meta property="og:image" content="https://yusukeshono.com/neutrino/img/og-en.jpg">'),
    ('<meta property="og:locale" content="ja_JP">', '<meta property="og:locale" content="en_US">'),
    ('<meta name="twitter:image" content="https://yusukeshono.com/neutrino/img/og.jpg">', '<meta name="twitter:image" content="https://yusukeshono.com/neutrino/img/og-en.jpg">'),
    ('<h1><small>ニュートリノの</small>えほん　全10巻</h1>', f'<h1><small>{e(S["h1small"])}</small>{e(S["h1"])}</h1>'),
    ('<p class="lead">5歳の息子のために作った、ニュートリノの絵本です。<br>太陽で生まれたニュートリノが、手のひらや地球を通り抜けていく様子を、全10巻で描いています。</p>',
     f'<p class="lead">{e(S["lead"])}</p>'),
    ('<a class="btn primary" href="pdf/neutrino-all.pdf" download>全10巻をPDFでダウンロード（10MB）</a>',
     f'<a class="btn primary" href="pdf/en/neutrino-all.pdf" download>Download all 10 volumes as PDF ({pdf_mb} MB)</a>'),
    ('<a class="btn ghost lang" href="en/" hreflang="en" lang="en">English</a>', '<a class="btn ghost lang" href="./" hreflang="ja" lang="ja">日本語</a>'),
    ('<div class="wrap">ニュートリノのえほん　全10巻</div>', f'<div class="wrap">{e(S["title"])}</div>'),
    ('aria-label="絵本リーダー"', 'aria-label="Picture book reader"'),
    ('aria-label="トップに戻る" title="トップに戻る"', 'aria-label="Back to top" title="Back to top"'),
    ('aria-label="読み聞かせ"', 'aria-label="Read aloud"'),
    ('aria-label="フルスクリーン"', 'aria-label="Full screen"'),
    ('<button type="button" class="top" id="endtop">トップに戻る</button>', '<button type="button" class="top" id="endtop">Back to top</button>'),
    ('<script src="anim/txt.js"></script>', f'<script src="anim/en.js?v={ver}"></script>'),
]
s = s.replace(f'<script src="anim/txt.js?v={ver}"></script>', '<script src="anim/txt.js"></script>')
for a, b in R:
    assert s.count(a) == 1, f"expected exactly one: {a[:60]}"
    s = s.replace(a, b)
os.makedirs(os.path.join(ROOT, "en"), exist_ok=True)
open(os.path.join(ROOT, "en", "index.html"), "w").write(s)
print("wrote en/index.html and anim/en.js")
