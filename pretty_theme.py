import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

CODE = r'''
  /* ---- Pretty theme (stickers + colourful buttons) ---- */
  (function () {
    var css = `
      #bSurvival,#bMistakes,#bSmartRev,#bCircuit,#bColorCode,#bOhm {
        position: relative !important; color: #fff !important; border: 0 !important;
        border-radius: 16px !important; padding: 14px 18px !important; margin: 8px 6px !important;
        font-weight: 800 !important; font-size: 15px !important;
        box-shadow: 0 6px 16px rgba(0,0,0,.25) !important; transition: transform .12s ease;
      }
      #bSurvival:active,#bMistakes:active,#bSmartRev:active,#bCircuit:active,#bColorCode:active,#bOhm:active {
        transform: scale(.96);
      }
      #bSurvival { background: linear-gradient(135deg,#f97316,#ef4444) !important; }
      #bMistakes { background: linear-gradient(135deg,#8b5cf6,#6d28d9) !important; }
      #bSmartRev { background: linear-gradient(135deg,#22c55e,#0d9488) !important; }
      #bCircuit  { background: linear-gradient(135deg,#0ea5e9,#2563eb) !important; }
      #bColorCode{ background: linear-gradient(135deg,#ec4899,#f59e0b) !important; }
      #bOhm      { background: linear-gradient(135deg,#facc15,#f97316) !important; color: #1f2937 !important; }
      #bSurvival::after,#bMistakes::after,#bSmartRev::after,#bCircuit::after,#bColorCode::after,#bOhm::after {
        position: absolute; top: -12px; right: -8px; font-size: 22px;
        transform: rotate(14deg); filter: drop-shadow(0 2px 2px rgba(0,0,0,.3));
      }
      #bSurvival::after { content: "\\1F525"; }
      #bMistakes::after { content: "\\1F9E0"; }
      #bSmartRev::after { content: "\\1F501"; }
      #bCircuit::after  { content: "\\2B50"; }
      #bColorCode::after{ content: "\\1F3A8"; }
      #bOhm::after      { content: "\\1F4A1"; }
      #ccOverlay > div,#olOverlay > div,#cqOverlay > div { border: 3px solid rgba(255,255,255,.18); }
    `;
    var st = document.createElement("style");
    st.id = "spark-pretty-theme";
    st.textContent = css;
    document.head.appendChild(st);
  })();
'''

def patch_html(html):
    m = re.search(r'(<script id="%s">)(.*?)(</script>)' % BLOCK_ID, html, re.S)
    if not m:
        sys.exit("Feature block not found")
    body = m.group(2)
    body = re.sub(r'\n  /\* ---- Pretty theme \(stickers \+ colourful buttons\) ---- \*/.*?\}\)\(\);\n', '\n', body, flags=re.S)
    idx = body.rfind("})();")
    if idx == -1:
        sys.exit("Block end not found")
    body = body[:idx] + CODE + body[idx:]
    return html[:m.start(2)] + body + html[m.end(2):]

if not os.path.exists(LIVE):
    sys.exit("Not found: " + LIVE)
text = open(LIVE, encoding="utf-8").read()
m = re.search(r'window\.__sparkBoot\("([^"]+)"\)', text)
if not m:
    sys.exit("Could not find __sparkBoot payload in live_app.js")
decoded = base64.b64decode(m.group(1)).decode("utf-8")
new_html = patch_html(decoded)
text = text[:m.start(1)] + base64.b64encode(new_html.encode("utf-8")).decode("ascii") + text[m.end(1):]
open(LIVE, "w", encoding="utf-8").write(text)
print("live_app.js: pretty theme applied")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    open(HTML, "w", encoding="utf-8").write(patch_html(html_text))
    print("index.html: pretty theme applied")
