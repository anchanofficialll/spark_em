import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Remove injected extra shells/bars so original default app structure stays intact
injected_blocks = [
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
    r'<!-- SPARK_PHOTO_THEME_ONLY_START -->.*?<!-- SPARK_PHOTO_THEME_ONLY_END -->',
]

for pat in injected_blocks:
    html = re.sub(pat, '', html, flags=re.S)

# 2. Apply ONLY the warm cream / deep navy / coral / pastel card design from the photo onto default elements
photo_theme_css = r"""
<!-- SPARK_PHOTO_THEME_ONLY_START -->
<style id="sparkPhotoDesignThemeCss">
  :root {
    --sp-cream-bg: #f6f3ee;
    --sp-card-white: #ffffff;
    --sp-navy-card: #142238;
    --sp-coral-accent: #ee866c;
    --sp-ink: #182230;
    --sp-muted-ink: #64748b;
    --sp-soft-border: rgba(24, 34, 48, 0.10);
    --sp-pastel-1: #f8e5e1;
    --sp-pastel-2: #e3f1eb;
    --sp-pastel-3: #ece8f8;
  }

  body {
    background: var(--sp-cream-bg) !important;
    color: var(--sp-ink) !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
  }

  /* Keep default cards clean, rounded, and warm white */
  .card, .panel, .box, .container > div, section, article {
    border-radius: 18px !important;
    border-color: var(--sp-soft-border) !important;
  }

  /* Primary / CTA buttons get the warm coral pill look from the photo */
  button.primary, .btn-primary, button[type="submit"] {
    background: var(--sp-coral-accent) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 999px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 16px rgba(238, 134, 108, 0.28) !important;
  }

  /* Standard default buttons stay clean, readable, and untouched in behavior */
  button {
    border-radius: 14px !important;
    font-weight: 700 !important;
  }

  input, select, textarea {
    background: #ffffff !important;
    color: var(--sp-ink) !important;
    border: 1px solid rgba(24, 34, 48, 0.16) !important;
    border-radius: 12px !important;
  }
</style>
<!-- SPARK_PHOTO_THEME_ONLY_END -->
"""

if "</head>" in html:
    html = html.replace("</head>", photo_theme_css + "\n</head>", 1)
else:
    html = photo_theme_css + html

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Keep default app intact and apply only photo color/card design" && git push')
print("DONE! DEFAULT APP RESTORED WITH PHOTO DESIGN THEME ONLY! v=", ver)
