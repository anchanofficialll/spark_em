import base64, json, os, re, time

BIN_ID = input("Enter JSONBin Bin ID: ").strip()
API_KEY = input("Enter JSONBin Master Key ($2a$...): ").strip()

if not BIN_ID or not API_KEY:
    print("❌ Bin ID and Master Key both are required for cross-device sync!")
    raise SystemExit(1)

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(
    r'var JSONBIN_BIN_ID\s*=\s*".*?";',
    f'var JSONBIN_BIN_ID = {json.dumps(BIN_ID)};',
    html
)
html = re.sub(
    r'var JSONBIN_API_KEY\s*=\s*".*?";',
    f'var JSONBIN_API_KEY = {json.dumps(API_KEY)};',
    html
)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Connect JSONBin for cross-device leaderboard sync" && git push')
print("🌐 CROSS-DEVICE LEADERBOARD LIVE PUSHED! v=", ver)
