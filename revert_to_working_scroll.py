import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove the aggressive !important scroll block that broke scrolling
html = re.sub(r'<!-- SPARK_CLEAN_SCROLL_ONLY_START -->.*?<!-- SPARK_CLEAN_SCROLL_ONLY_END -->', '', html, flags=re.S)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove conflicting scroll override and restore normal scrolling" && git push')
print("CONFLICTING SCROLL OVERRIDE REMOVED! v=", ver)
