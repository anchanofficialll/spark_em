import base64, json, os

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

banner = '<div style="background:#f59e0b;color:#000;padding:10px;text-align:center;font-weight:bold;font-size:16px;">⚡ LIVE TEST BANNER WORKING! ⚡</div>'
html = html.replace(banner, "")
html = html.replace(" ⚡ (Live Test)", "")

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Clean live production build" && git push')
print("CLEAN PRODUCTION PUSH DONE!")
