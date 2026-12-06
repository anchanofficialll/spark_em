import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove recent custom injected blocks that could cause layout/JS conflicts
blocks_to_strip = [
    r'<!-- SPARK_QUIZ_FIT_NO_WHITE_START -->.*?<!-- SPARK_QUIZ_FIT_NO_WHITE_END -->',
    r'<!-- SPARK_PHOTO_THEME_ONLY_START -->.*?<!-- SPARK_PHOTO_THEME_ONLY_END -->',
    r'<!-- SPARK_LEARN_DASHBOARD_START -->.*?<!-- SPARK_LEARN_DASHBOARD_END -->',
    r'<!-- SPARK_NINE_MASTER_START -->.*?<!-- SPARK_NINE_MASTER_END -->',
    r'<!-- SPARK_RESTORE_TOP_3_START -->.*?<!-- SPARK_RESTORE_TOP_3_END -->',
    r'<!-- SPARK_EXACT_LAYOUT_START -->.*?<!-- SPARK_EXACT_LAYOUT_END -->',
    r'<!-- SPARK_THREE_IN_ONE_START -->.*?<!-- SPARK_THREE_IN_ONE_END -->',
    r'<!-- SPARK_HIDE_OLD_CONTROLS_START -->.*?<!-- SPARK_HIDE_OLD_CONTROLS_END -->',
    r'<!-- SPARK_GENZ_UPGRADE_START -->.*?<!-- SPARK_GENZ_UPGRADE_END -->',
    r'<!-- SPARK_MAG_DRAWER_START -->.*?<!-- SPARK_MAG_DRAWER_END -->',
    r'<!-- SPARK_TEACHER_ATT_PROFILE_START -->.*?<!-- SPARK_TEACHER_ATT_PROFILE_END -->',
    r'<!-- SPARK_JOSH_OVERHAUL_START -->.*?<!-- SPARK_JOSH_OVERHAUL_END -->',
]

for pat in blocks_to_strip:
    html = re.sub(pat, '', html, flags=re.S)

# Keep background clean without white bottom gap
safe_css = """
<!-- SPARK_SAFE_BASE_START -->
<style id="sparkSafeBaseCss">
  html, body {
    background-color: #f6f3ee;
    max-width: 100vw;
    overflow-x: hidden;
  }
</style>
<!-- SPARK_SAFE_BASE_END -->
"""

html = re.sub(r'<!-- SPARK_SAFE_BASE_START -->.*?<!-- SPARK_SAFE_BASE_END -->', '', html, flags=re.S)
if "</head>" in html:
    html = html.replace("</head>", safe_css + "\n</head>", 1)
else:
    html = safe_css + html

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

# Rebuild live_app.js cleanly
b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

# Check git status & push
os.system("git status -s")
os.system('git add . && git commit -m "Recover clean working SPARK EM app and rebuild live_app.js" && git push')
print("RECOVERED & PUSHED! v=", ver)
