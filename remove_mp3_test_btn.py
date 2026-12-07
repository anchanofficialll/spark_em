import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

# Remove quick test button creation logic while keeping right-answer MP3 playback intact
html = re.sub(
    r'function addQuickMp3TestBtn\(\)\{.*?\}\s*setInterval\(addQuickMp3TestBtn,\s*1000\);',
    '',
    html,
    flags=re.S
)
html = re.sub(r'<button[^>]*id=["\']sparkMp3TestBtn["\'][^>]*>.*?</button>', '', html, flags=re.S)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove temporary Test MP3 button after verifying right-answer audio" && git push')
print("TEST MP3 BUTTON REMOVED & PUSHED! v=", ver)
