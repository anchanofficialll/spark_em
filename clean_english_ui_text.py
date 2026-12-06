import base64, json, os, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

replacements = [
    ("Electronic Mechanic • Full Josh", "Electronic Mechanic • ITI Practice"),
    ("<h2>Full Josh Arena</h2>", "<h2>Welcome to SPARK EM</h2>"),
    ("Type your name & jump straight into high-voltage practice", "Enter your name to begin your practice session"),
    ("Enter With Full Josh 🚀", "Continue →"),
]

for old_txt, new_txt in replacements:
    html = html.replace(old_txt, new_txt)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Update UI labels to clean professional English" && git push')
print("✨ CLEAN ENGLISH UI LABELS PUSHED! v=", ver)
