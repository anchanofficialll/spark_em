import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

CODE = r'''
  /* ---- Scroll smoothing ---- */
  (function () {
    var st = document.createElement("style");
    st.id = "spark-scroll-perf";
    st.textContent = "html,body{overscroll-behavior-y:contain;-webkit-tap-highlight-color:transparent}" +
      "*{scroll-behavior:auto!important}" +
      ".scroll,[style*='overflow-y:auto'],[style*='overflow-y: auto']{-webkit-overflow-scrolling:touch;will-change:scroll-position}";
    document.head.appendChild(st);
  })();
'''

def patch_html(html):
    m = re.search(r'(<script id="%s">)(.*?)(</script>)' % BLOCK_ID, html, re.S)
    if not m:
        sys.exit("Feature block not found")
    body = m.group(2)
    body = re.sub(r'\n  /\* ---- Scroll smoothing ---- \*/.*?\}\)\(\);\n', '\n', body, flags=re.S)
    body = body.replace("setInterval(srEnsure, 1000);", "setInterval(srEnsure, 2000);")
    body = body.replace("setInterval(cqEnsure, 1000);", "setInterval(cqEnsure, 2000);")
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
print("live_app.js: scroll smoothing applied")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    open(HTML, "w", encoding="utf-8").write(patch_html(html_text))
    print("index.html: scroll smoothing applied")
