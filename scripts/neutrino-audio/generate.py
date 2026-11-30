"""Regenerate read-aloud audio for public/neutrino from text.py.

    pip install pyopenjtalk numpy   (ffmpeg required)
    python scripts/neutrino-audio/generate.py            # all pages
    python scripts/neutrino-audio/generate.py 127 128    # specific pages

After adding/removing pages, update the AUD list in public/neutrino/index.html.
"""
import os, runpy, subprocess, sys, tempfile, wave
import numpy as np, pyopenjtalk

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "public", "neutrino", "audio")
T = runpy.run_path(os.path.join(HERE, "text.py"))["T"]
pages = [int(a) for a in sys.argv[1:]] or sorted(T)
for n in pages:
    x, sr = pyopenjtalk.tts(T[n], speed=0.88)
    x = np.concatenate([np.zeros(int(sr * .15)), x, np.zeros(int(sr * .2))])
    x = np.clip(x / max(1, np.abs(x).max()) * .9 * 32767, -32768, 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        with wave.open(f.name, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f.name, "-ar", "24000", "-ac", "1",
                        "-c:a", "libmp3lame", "-b:a", "48k", os.path.join(OUT, f"p{n:03d}.mp3")], check=True)
    print(n, pyopenjtalk.g2p(T[n], kana=True))
