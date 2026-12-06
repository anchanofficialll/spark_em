import base64, json, os

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

banner = '<div style="background:#f59e0b;color:#000;padding:10px;text-align:center;font-weight:bold;font-size:16px;">⚡ LIVE TEST BANNER WORKING! ⚡</div>'

# Remove old banner if present
html = html.replace(banner, "")

# Inject right after <body...>
import re
new_html, count = re.subn(r'(<body[^>]*>)', r'\1' + banner, html, count=1, flags=re.IGNORECASE)

if count == 0:
    new_html = banner + html

b64 = base64.b64encode(new_html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Inject live test banner" && git push')
print("BANNER INJECTED & PUSHED! Count:", count)
