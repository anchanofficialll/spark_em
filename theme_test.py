import base64, json, os, re

with open("index_default_backup.html", "r", encoding="utf-8") as f:
    html = f.read()

neon_css = """
<style id="temp-neon-theme">
  body {
    background: linear-gradient(135deg, #090d16 0%, #111827 50%, #0f172a 100%) !important;
    color: #e2e8f0 !important;
  }
  .card, [class*="card"], section, header {
    background: rgba(15, 23, 42, 0.85) !important;
    border: 1px solid rgba(56, 189, 248, 0.35) !important;
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.15) !important;
    color: #f8fafc !important;
  }
  h1, h2, h3, strong {
    color: #38bdf8 !important;
    text-shadow: 0 0 8px rgba(56, 189, 248, 0.4);
  }
  button {
    border-radius: 12px !important;
    box-shadow: 0 0 12px rgba(34, 197, 94, 0.25) !important;
  }
</style>
"""

neon_bar = '<div style="background:linear-gradient(90deg,#06b6d4,#8b5cf6,#ec4899);color:#fff;padding:10px;text-align:center;font-weight:bold;letter-spacing:1px;font-size:14px;">⚡ SPARK EM • NEON TEST LAYOUT ⚡</div>'

html = html.replace("</head>", neon_css + "</head>", 1)
html, _ = re.subn(r'(<body[^>]*>)', r'\1' + neon_bar, html, count=1, flags=re.IGNORECASE)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Temp Neon layout test" && git push')
print("NEON LAYOUT PUSHED! Wait 1-2 mins and open app!")
