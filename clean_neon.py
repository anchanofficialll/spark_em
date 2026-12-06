import base64, json, os, re

with open("index_default_backup.html", "r", encoding="utf-8") as f:
    html = f.read()

# Clean any old test text from backup too
html = html.replace(" ⚡ (Live Test)", "").replace("⚡ (Live Test)", "")
with open("index_default_backup.html", "w", encoding="utf-8") as f:
    f.write(html)

neon_css = """
<style id="clean-neon-theme">
  body {
    background: linear-gradient(135deg, #090d16 0%, #111827 50%, #0f172a 100%) !important;
    color: #e2e8f0 !important;
  }
  .card, [class*="card"], section, header {
    background: rgba(15, 23, 42, 0.88) !important;
    border: 1px solid rgba(56, 189, 248, 0.3) !important;
    color: #f8fafc !important;
  }
  button {
    border-radius: 12px !important;
  }
</style>
"""

html = html.replace("</head>", neon_css + "</head>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Clean layout without test text" && git push')
print("CLEAN LAYOUT PUSHED!")
