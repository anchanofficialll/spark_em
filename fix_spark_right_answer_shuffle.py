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
START = "<!-- SPARK_SHUFFLE_SINGLE_SFX_START -->"
END = "<!-- SPARK_SHUFFLE_SINGLE_SFX_END -->"

def fail(message):
    print("ERROR:", message)
    sys.exit(1)

if not INDEX.is_file() or not LIVE.is_file():
    fail("Run this script from the spark_em project folder; index.html and live_app.js must be present.")

html = INDEX.read_text(encoding="utf-8")

# Preserve the two currently embedded shuffle sounds before removing the
# duplicate click-listener implementation that causes the overlap.
uris = []
for name in ("URI1", "URI2"):
    match = re.search(r'var\s+' + name + r'\s*=\s*"(data:audio/mpeg;base64,[^"]+)"\s*;', html)
    if not match:
        fail(f"Could not locate embedded {name} audio. No files were changed.")
    uris.append(match.group(1))

if START not in html or END not in html:
    fail("Could not find the existing shuffle-audio block. No files were changed.")
if html.count(START) != 1 or html.count(END) != 1:
    fail("Unexpected duplicate shuffle-audio markers. No files were changed.")

# Remove the old global click listener; the quiz's own pickO() handler will
# be the single trigger for right-answer playback.
start = html.index(START)
end = html.index(END, start) + len(END)
html = html[:start] + html[end:]

old_pool = 'right:["audio_3.mp3"]'
if html.count(old_pool) != 1:
    fail("Could not uniquely find the built-in right-answer audio pool. No files were changed.")

# The built-in playPool()/stopA() now chooses one of all three clips and
# stops the previous clip before starting the next one.
new_pool = 'right:["audio_3.mp3",' + ",".join('"' + u + '"' for u in uris) + ']'
html = html.replace(old_pool, new_pool, 1)

# Keep the wrapper synchronized with index.html.
live_old = LIVE.read_text(encoding="utf-8")
m = re.fullmatch(r'(/\*\s*v=\d+\s*\*/\s*\nwindow\.__sparkBoot\(")([A-Za-z0-9+/=]+)("\);\s*)', live_old, re.S)
if not m:
    fail("Unexpected live_app.js wrapper format. No files were changed.")
wrapper_prefix, _, wrapper_suffix = m.groups()
encoded = base64.b64encode(html.encode("utf-8")).decode("ascii")
live_new = wrapper_prefix + encoded + wrapper_suffix

# Validate that the generated wrapper decodes to the exact HTML.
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
