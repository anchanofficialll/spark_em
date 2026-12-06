import base64, json, os

with open("index.html", "rb") as f:
    b64 = base64.b64encode(f.read()).decode("ascii")

with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Live JS update" && git push')
print("LIVE PUSH DONE!")
