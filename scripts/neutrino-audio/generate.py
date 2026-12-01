"""Generate read-aloud audio for public/neutrino with OpenAI gpt-4o-mini-tts (voice: shimmer).

Each volume is read in one continuous call (script.py, kanji-kana text) so intonation flows across
pages, then split into per-page files by aligning a word-timestamped transcript to the script.
Every page is checked by transcribing it again; volumes are regenerated (up to ATTEMPTS times) and
the best-matching take of each page is kept.

    pip install pyopenjtalk          # ffmpeg is also required
    OPENAI_API_KEY=sk-... python scripts/neutrino-audio/generate.py        # all volumes
    OPENAI_API_KEY=sk-... python scripts/neutrino-audio/generate.py 3 7    # volumes 3 and 7
    OPENAI_API_KEY=sk-... python scripts/neutrino-audio/generate.py --en   # English edition (audio/en/)
"""
import difflib, json, os, re, runpy, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request, uuid
from concurrent.futures import ThreadPoolExecutor
import pyopenjtalk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import accent

MODEL, VOICE = "gpt-4o-mini-tts", "shimmer"
INSTRUCTIONS = (
    "あなたは、5歳の子どもに絵本を読み聞かせている、やさしい大人です。"
    "ひざの上の子どもに語りかけるように、あたたかく、ゆっくり、自然な日本語で読んでください。"
    "アナウンサーのような硬い読み方や、大げさな演技はしないでください。"
    "文が「、」で終わっているときは、次に続く気持ちで、語尾を下げきらずに読みます。"
    "問いかけの文は、子どもに本当にたずねるように。"
    "「すうっ」は、粒がそっと通り抜ける様子を表す、やわらかい擬音です。"
    "「ニュートリノ」のアクセント：「ニュ」は低く、「ー」で高く上がり、「トリノ」で下がります（ニュー↑トリノ↓、東京式の中高型）。毎回同じアクセントで。"
    "一語一語の子音をていねいに、聞き取りやすく。"
    "空行はページをめくる区切りです。空行ごとに、1.5秒ほどしっかり間をあけてください。")
VOL_STARTS = [1, 19, 37, 55, 73, 91, 109, 127, 147, 161, 177]
ATTEMPTS, GOOD = 6, 0.85

HERE = os.path.dirname(os.path.abspath(__file__))
EN = "--en" in sys.argv
LANG = "en" if EN else "ja"
OUT = os.path.join(HERE, "..", "..", "public", "neutrino", "audio", *(["en"] if EN else []))
if EN:
    P = runpy.run_path(os.path.join(HERE, "..", "neutrino-en", "content.py"))["narration"]()
    INSTRUCTIONS = (
        "You are a gentle grown-up reading a picture book aloud to a five-year-old on your lap. "
        "Read warmly, slowly and naturally, like a parent at bedtime, not like a narrator or announcer, and without overacting. "
        "When a line ends with a comma or an ellipsis, keep the feeling that the sentence continues. "
        "Ask questions as if you really want the child to answer. "
        "\"Whoosh\" is a soft sound of a tiny particle slipping through. Pronounce \"neutrino\" clearly. "
        "A blank line is a page turn: pause for about one and a half seconds at each blank line.")
else:
    P = runpy.run_path(os.path.join(HERE, "script.py"))["P"]
KEY = os.environ.get("OPENAI_API_KEY", "")
API = "https://api.openai.com/v1/audio/"


def request(url, body, ctype):
    for i in range(5):
        try:
            req = urllib.request.Request(url, data=body, headers={"Authorization": f"Bearer {KEY}", "Content-Type": ctype})
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429 or i == 4:
                raise
        except (urllib.error.URLError, TimeoutError):
            if i == 4:
                raise
        time.sleep(3 * (i + 1))


def transcribe(path, model, extra=()):
    b = uuid.uuid4().hex
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
             for k, v in [("model", model), ("language", LANG), *extra]]
    parts += [f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(path)}"\r\n'
              f'Content-Type: application/octet-stream\r\n\r\n'.encode(), open(path, "rb").read(), f"\r\n--{b}--\r\n".encode()]
    return json.loads(request(API + "transcriptions", b"".join(parts), f"multipart/form-data; boundary={b}"))


def kana(s):
    if EN:
        return re.sub(r"[^a-z0-9]", "", s.lower())
    return re.sub(r"[^ァ-ヴー]", "", pyopenjtalk.g2p(s, kana=True))


def score(expected, heard):
    a, b = kana(expected), kana(heard)
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a else 1.0


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def silences(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-45dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", err)), map(float, re.findall(r"silence_end: ([\d.]+)", err))))


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


def take(pages, tmp):
    """One continuous reading of `pages`, split into per-page mp3s. Returns {page: (score, path, heard)}."""
    wav = os.path.join(tmp, "full.wav")
    body = json.dumps({"model": MODEL, "voice": VOICE, "input": "\n\n".join(P[n] for n in pages),
                       "instructions": INSTRUCTIONS, "response_format": "wav"}).encode()
    open(wav, "wb").write(request(API + "speech", body, "application/json"))
    words = transcribe(wav, "whisper-1", [("response_format", "verbose_json"), ("timestamp_granularities[]", "word")])["words"]
    stream, times = [], []
    for w in words:
        k = kana(w["word"])
        for i, _ in enumerate(k):
            stream.append(k[i]); times.append(w["start"] + (w["end"] - w["start"]) * i / max(1, len(k)))
    script, starts = "", []
    for n in pages:
        starts.append(len(script)); script += kana(P[n])
    m = {}
    for a, b, size in difflib.SequenceMatcher(None, script, "".join(stream), autojunk=False).get_matching_blocks():
        m.update({a + i: b + i for i in range(size)})
    t_at = lambda ci: next((times[m[ci + d]] for d in range(8) if ci + d in m), None)
    sil, dur = silences(wav), duration(wav)
    bounds = [0.0]
    for i in range(1, len(pages)):
        t = t_at(starts[i])
        if t is None:
            nxt = next((t_at(starts[j]) for j in range(i + 1, len(pages)) if t_at(starts[j]) is not None), dur)
            gaps = [(e - s, (s + e) / 2) for s, e in sil if bounds[-1] + 0.5 < (s + e) / 2 < nxt - 0.3]
            if gaps:
                bounds.append(max(gaps)[1]); continue
            t = bounds[-1] + (nxt - bounds[-1]) / 2
        cand = [(abs(e - t), (s + e) / 2) for s, e in sil if s < t + 0.4 and (s + e) / 2 > bounds[-1] + 0.3]
        bounds.append(min(cand)[1] if cand else t)
    bounds.append(dur)
    res = {}
    for i, n in enumerate(pages):
        out = os.path.join(tmp, f"p{n:03d}.mp3")
        if bounds[i + 1] - bounds[i] < 0.2:
            res[n] = (0.0, None, ""); continue
        ff("-i", wav, "-ss", f"{bounds[i]:.3f}", "-to", f"{bounds[i + 1]:.3f}", "-af",
           "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
           "silenceremove=start_periods=1:start_threshold=-50dB,areverse,adelay=150,apad=pad_dur=0.3",
           "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "64k", out)
        try:
            heard = transcribe(out, "gpt-4o-transcribe")["text"]
        except urllib.error.HTTPError:
            heard = ""
        res[n] = (score(P[n], heard), out, heard)
    return res


def volume(v):
    pages = [n for n in sorted(P) if VOL_STARTS[v - 1] <= n < VOL_STARTS[v]]
    best, log = {}, []
    with tempfile.TemporaryDirectory() as root:
        for a in range(ATTEMPTS):
            tmp = os.path.join(root, str(a)); os.makedirs(tmp)
            try:
                res = take(pages, tmp)
            except Exception as e:
                log.append(f"  attempt {a + 1}: error {e}"); continue
            for n, r in res.items():
                if not r[1]:
                    continue
                acc = True
                if not EN and "ニュートリノ" in P[n] and r[0] >= GOOD:
                    try:
                        m_ = accent.analyse(r[1])
                        acc = bool(m_) and all(x["fall"] < -1.5 and x["rise"] > -1.5 for x in m_)
                    except Exception:
                        acc = False
                r = (r[0], r[1], r[2], acc)
                if n not in best or (r[3], r[0] >= GOOD, r[0]) > (best[n][3], best[n][0] >= GOOD, best[n][0]):
                    best[n] = r
            # very short pages (e.g. "Whoosh.") are judged leniently: spelling of a sound varies in transcripts
            worst = min((best.get(n, (0,))[0] + (0.3 if len(kana(P[n])) <= 8 else 0) for n in pages))
            if not all(best.get(n, (0, 0, 0, False))[3] for n in pages):
                worst = min(worst, 0)
            log.append(f"  attempt {a + 1}: worst page score {worst:.2f}")
            if worst >= GOOD:
                break
        for n in pages:
            if n in best:
                shutil.copy(best[n][1], os.path.join(OUT, f"p{n:03d}.mp3"))
    lines = [f"vol {v}"] + log + [f"  p{n}\t{best[n][0]:.2f}{'' if best[n][3] else ' ACCENT?'}\t{P[n]}\t→ {best[n][2]}" if n in best else f"  p{n}\tMISSING"
                                  for n in pages]
    return "\n".join(lines)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    vols = [int(a) for a in sys.argv[1:] if a.isdigit()] or range(1, 11)
    with ThreadPoolExecutor(3) as ex:
        for report in ex.map(volume, vols):
            print(report, flush=True)
