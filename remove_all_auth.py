import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove all injected auth, logout fix, and secret key hook blocks
blocks = [
    r'<!-- SPARK_AUTH_FLOW_START -->.*?<!-- SPARK_AUTH_FLOW_END -->',
    r'<!-- SPARK_FORCE_LOGOUT_FIX_START -->.*?<!-- SPARK_FORCE_LOGOUT_FIX_END -->',
    r'<!-- SPARK_SECRET_KEY_HOOK_START -->.*?<!-- SPARK_SECRET_KEY_HOOK_END -->',
    r'<!-- SPARK_REPLACE_RESTORE_START -->.*?<!-- SPARK_REPLACE_RESTORE_END -->',
    r'<!-- SPARK_SCHOOL_TAG_START -->.*?<!-- SPARK_SCHOOL_TAG_END -->',
]

for pat in blocks:
    html = re.sub(pat, '', html, flags=re.S)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove all login/signup overlays and restore clean app flow" && git push')
print("🧹 ALL LOGIN & SIGNUP REMOVED! CLEAN APP PUSHED! v=", ver)
