import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

CODE = r'''
  /* ---- Design layer (shapes, glows, subtle backdrop) ---- */
  (function () {
    var css = `
      body {
        background-image:
          radial-gradient(circle at 12% 0%, rgba(168,85,247,.16), transparent 42%),
          radial-gradient(circle at 92% 8%, rgba(34,197,94,.14), transparent 40%),
          radial-gradient(circle at 50% 100%, rgba(14,165,233,.12), transparent 45%) !important;
        background-attachment: fixed !important;
      }
      .box, .sp-card, .stat-card, .sp-box, .emq-sheet, .supBox, .sp-modal > div {
        border-radius: 20px !important;
        box-shadow: 0 10px 28px rgba(15,23,42,.14), 0 2px 6px rgba(15,23,42,.08) !important;
        border: 1px solid rgba(148,163,184,.25) !important;
      }
      .btn, .btn2, .btnG, .btnR, .sp-btn {
        border-radius: 14px !important;
        letter-spacing: .3px;
        transition: transform .12s ease, box-shadow .12s ease, filter .12s ease;
      }
      .btn:active, .btn2:active, .btnG:active, .btnR:active, .sp-btn:active {
        transform: translateY(1px) scale(.98);
      }
      .btn:hover, .btn2:hover, .sp-btn:hover { filter: brightness(1.06); }
      .pill {
        border-radius: 999px !important;
        padding: 4px 12px !important;
        font-weight: 700 !important;
        letter-spacing: .2px;
      }
      .inp, .sp-inp, .spark-sec-input {
        border-radius: 12px !important;
        transition: border-color .15s ease, box-shadow .15s ease;
      }
      .inp:focus, .sp-inp:focus, .spark-sec-input:focus {
        outline: none !important;
        border-color: #a855f7 !important;
        box-shadow: 0 0 0 3px rgba(168,85,247,.25) !important;
      }
      .opt {
        border-radius: 14px !important;
        transition: transform .12s ease, box-shadow .2s ease;
      }
      .opt:active { transform: scale(.98); }
      .opt.ok { box-shadow: 0 0 0 3px rgba(34,197,94,.45), 0 6px 18px rgba(34,197,94,.25) !important; }
      .opt.bad { box-shadow: 0 0 0 3px rgba(239,68,68,.45), 0 6px 18px rgba(239,68,68,.25) !important; }
      ::-webkit-scrollbar { width: 8px; height: 8px; }
      ::-webkit-scrollbar-thumb { background: rgba(148,163,184,.45); border-radius: 8px; }
      ::-webkit-scrollbar-track { background: transparent; }
      ::selection { background: rgba(168,85,247,.35); }
    `;
    var st = document.createElement("style");
    st.id = "spark-design-layer";
    st.textContent = css;
    document.head.appendChild(st);
  })();
'''

def patch_html(html):
    m = re.search(r'(<script id="%s">)(.*?)(</script>)' % BLOCK_ID, html, re.S)
    if not m:
        sys.exit("Feature block not found")
    body = m.group(2)
    body = re.sub(r'\n  /\* ---- Design layer \(shapes, glows, subtle backdrop\) ---- \*/.*?\}\)\(\);\n', '\n', body, flags=re.S)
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
print("live_app.js: design layer applied")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    open(HTML, "w", encoding="utf-8").write(patch_html(html_text))
    print("index.html: design layer applied")
