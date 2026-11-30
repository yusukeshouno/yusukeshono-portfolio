"""Regenerate read-aloud audio for public/neutrino from text.py with OpenAI gpt-4o-mini-tts.

    OPENAI_API_KEY=sk-... python scripts/neutrino-audio/generate.py            # all pages
    OPENAI_API_KEY=sk-... python scripts/neutrino-audio/generate.py 127 128    # specific pages

Requires ffmpeg. After adding/removing pages, update the AUD list in public/neutrino/index.html.
"""
import json, os, runpy, subprocess, sys, tempfile, urllib.request
from concurrent.futures import ThreadPoolExecutor

MODEL = "gpt-4o-mini-tts"
VOICE = "coral"
INSTRUCTIONS = ("日本語の絵本を、5歳の子どもに読み聞かせるように話してください。"
                "やさしく、あたたかく、ゆっくり。自然な日本語のイントネーションで。")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "public", "neutrino", "audio")
T = runpy.run_path(os.path.join(HERE, "text.py"))["T"]
KEY = os.environ.get("OPENAI_API_KEY", "")


def gen(n):
    body = json.dumps({"model": MODEL, "voice": VOICE, "input": T[n],
                       "instructions": INSTRUCTIONS, "response_format": "mp3"}).encode()
    req = urllib.request.Request("https://api.openai.com/v1/audio/speech", data=body, headers={
        "Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                audio = r.read()
            break
        except Exception as e:
            if attempt == 3:
                raise
    with tempfile.NamedTemporaryFile(suffix=".mp3") as f:
        f.write(audio); f.flush()
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f.name, "-ac", "1", "-ar", "24000",
                        "-c:a", "libmp3lame", "-b:a", "64k", os.path.join(OUT, f"p{n:03d}.mp3")], check=True)
    return n


if __name__ == "__main__":
    pages = [int(a) for a in sys.argv[1:]] or sorted(T)
    with ThreadPoolExecutor(4) as ex:
        for n in ex.map(gen, pages):
            print(n, T[n], flush=True)
