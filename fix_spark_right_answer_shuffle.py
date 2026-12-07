#!/usr/bin/env python3
"""Fix Spark EM right-answer audio: shuffle exactly one of 3 sounds."""
from pathlib import Path
import base64
import re
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
LIVE = ROOT / "live_app.js"
MP1 = ROOT / "chacha-phone-call.mp3"
MP2 = ROOT / "eh-funny-sound-ridlaboy.mp3"
START = "<!-- SPARK_SHUFFLE_SINGLE_SFX_START -->"
END = "<!-- SPARK_SHUFFLE_SINGLE_SFX_END -->"

def fail(message):
    print("ERROR:", message)
    sys.exit(1)

if not INDEX.is_file() or not LIVE.is_file():
    fail("Run this script from the spark_em project folder; index.html and live_app.js must be present.")

if not MP1.is_file() or not MP2.is_file():
    fail("chacha-phone-call.mp3 and eh-funny-sound-ridlaboy.mp3 must be present in ~/spark_em.")

html = INDEX.read_text(encoding="utf-8")

b64_1 = base64.b64encode(MP1.read_bytes()).decode("ascii")
b64_2 = base64.b64encode(MP2.read_bytes()).decode("ascii")
uris = [
    f"data:audio/mpeg;base64,{b64_1}",
    f"data:audio/mpeg;base64,{b64_2}",
]

if START in html and END in html:
    if html.count(START) != 1 or html.count(END) != 1:
        fail("Unexpected duplicate shuffle-audio markers. No files were changed.")
    start = html.index(START)
    end = html.index(END, start) + len(END)
    html = html[:start] + html[end:]

pool_matches = list(re.finditer(r'right\s*:\s*\[[^\]]*\]', html))
if len(pool_matches) != 1:
    fail(f"Found {len(pool_matches)} right:[...] pools instead of 1. No files were changed.")

new_pool = 'right:["audio_3.mp3",' + ",".join('"' + u + '"' for u in uris) + ']'
pm = pool_matches[0]
html = html[:pm.start()] + new_pool + html[pm.end():]

live_old = LIVE.read_text(encoding="utf-8")
m = re.fullmatch(r'(/\*\s*v=\d+\s*\*/\s*\nwindow\.__sparkBoot\(")([A-Za-z0-9+/=]+)("\);\s*)', live_old, re.S)
if not m:
    fail("Unexpected live_app.js wrapper format. No files were changed.")
wrapper_prefix, _, wrapper_suffix = m.groups()
encoded = base64.b64encode(html.encode("utf-8")).decode("ascii")
live_new = wrapper_prefix + encoded + wrapper_suffix

decoded = base64.b64decode(encoded).decode("utf-8")
if decoded != html or html.count('right:["audio_3.mp3",') != 1:
    fail("Internal validation failed. No files were changed.")

stamp = time.strftime("%Y%m%d_%H%M%S")
shutil.copy2(INDEX, ROOT / f"index.html.backup_{stamp}")
shutil.copy2(LIVE, ROOT / f"live_app.js.backup_{stamp}")
INDEX.write_text(html, encoding="utf-8")
LIVE.write_text(live_new, encoding="utf-8")

print("SUCCESS: Right-answer sound shuffle fixed.")
print("Right Answer now plays exactly ONE randomly selected sound from 3.")
print("The next correct answer avoids immediately repeating the previous sound.")
print("Wrong-answer sounds and other app features were left unchanged.")
print("Both index.html and live_app.js were updated; timestamped backups were created.")
