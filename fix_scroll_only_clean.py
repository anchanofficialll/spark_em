import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove previous scroll/zoom blocks that added touch event preventDefault
for pat in [
    r'<!-- SPARK_NO_ZOOM_NATIVE_120HZ_START -->.*?<!-- SPARK_NO_ZOOM_NATIVE_120HZ_END -->',
    r'<!-- SPARK_CLEAN_SCROLL_ONLY_START -->.*?<!-- SPARK_CLEAN_SCROLL_ONLY_END -->',
]:
    html = re.sub(pat, '', html, flags=re.S)

clean_scroll_block = r"""
<!-- SPARK_CLEAN_SCROLL_ONLY_START -->
<style id="sparkCleanScrollOnlyCss">
  html, body {
    overflow-x: hidden !important;
    overflow-y: auto !important;
    height: auto !important;
    min-height: 100% !important;
    max-height: none !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y !important;
  }

  div, section, main, article, aside, ul, ol {
    touch-action: pan-y !important;
  }
</style>
<!-- SPARK_CLEAN_SCROLL_ONLY_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", clean_scroll_block + "\n</body>", 1)
else:
    html = html + clean_scroll_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Restore clean native vertical scroll without touch event blocks" && git push')
print("CLEAN SCROLL RESTORED & PUSHED! v=", ver)
