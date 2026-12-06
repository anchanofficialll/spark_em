import base64, json, os, re

# Pick ONLY real token (contains ':') and real chat id (digits) from update_spark_tg.py
txt = open("update_spark_tg.py", "r", encoding="utf-8").read()
tm = re.search(r'TG_BOT_TOKEN\s*=\s*"(\d+:[^"]+)"', txt)
cm = re.search(r'TG_CHAT_ID\s*=\s*"(-?\d+)"', txt)

TG_BOT_TOKEN = tm.group(1) if tm else input("Enter real TG_BOT_TOKEN: ").strip()
TG_CHAT_ID = cm.group(1) if cm else input("Enter real TG_CHAT_ID: ").strip()

print("✅ Using Token:", TG_BOT_TOKEN[:12] + "...")
print("✅ Using Chat ID:", TG_CHAT_ID)

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'var TG_TOKEN\s*=\s*"[^"]*";', f'var TG_TOKEN = "{TG_BOT_TOKEN}";', html)
html = re.sub(r'var TG_CHAT_ID\s*=\s*"[^"]*";', f'var TG_CHAT_ID = "{TG_CHAT_ID}";', html)

# Restore reliable no-cors fetch
html = html.replace('fetch(url).catch(', 'fetch(url, {mode:"no-cors"}).catch(')

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix real Telegram token & chat id" && git push')
print("🚀 REAL TOKEN RESTORED & PUSHED!")
