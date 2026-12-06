import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Replace explicit overflow-y: hidden or 100vh locks on html/body/main/app wrappers
html = re.sub(
    r'(html\s*,\s*body\s*\{[^}]*?)overflow\s*:\s*hidden\s*;?',
    r'\1overflow-x: hidden; overflow-y: auto;',
    html,
    flags=re.I | re.S
)
html = re.sub(r'overflow-y\s*:\s*hidden\s*;?', 'overflow-y: auto;', html, flags=re.I)
html = re.sub(r'touch-action\s*:\s*none\s*;?', 'touch-action: pan-y;', html, flags=re.I)

# Remove previous scroll blocks and add clean native scroll rule at end of body
html = re.sub(r'<!-- SPARK_FULL_SCROLL_FIX_START -->.*?<!-- SPARK_FULL_SCROLL_FIX_END -->', '', html, flags=re.S)

block = r"""
<!-- SPARK_FULL_SCROLL_FIX_START -->
<style id="sparkFullScrollFix">
  html {
    overflow-x: hidden !important;
    overflow-y: scroll !important;
    height: auto !important;
    min-height: 100% !important;
    -webkit-overflow-scrolling: touch !important;
  }
  body {
    overflow-x: hidden !important;
    overflow-y: visible !important;
    height: auto !important;
    min-height: 100% !important;
    max-height: none !important;
    -webkit-overflow-scrolling: touch !important;
  }
</style>
<!-- SPARK_FULL_SCROLL_FIX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", block + "\n</body>", 1)
else:
    html = html + block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Find and fix scroll blockers across full index.html and live_app.js" && git push')
print("FULL SCROLL FIX APPLIED & PUSHED! v=", ver)
