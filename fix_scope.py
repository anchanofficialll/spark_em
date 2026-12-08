import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

# Runs INSIDE the features IIFE, so getMistakes/addMistake/removeMistake/isMistakeMode are in scope.
CODE = r'''
  /* ---- Smart Revision (spaced repetition) ---- */
  var SR_KEY = "EMQ_SMART_REVISION_V1", SR_DAY = 86400000, SR_STEPS = [0, 1, 3];
  var SR_FLOAT = "position:fixed;right:12px;bottom:90px;z-index:9999;padding:10px 14px;border-radius:12px;border:0;background:#1f8a5b;color:#fff;font-weight:700;box-shadow:0 4px 14px rgba(0,0,0,.3)";
  function srLoad(){ try { return JSON.parse(localStorage.getItem(SR_KEY) || "{}") || {}; } catch (e) { return {}; } }
  function srSave(d){ try { localStorage.setItem(SR_KEY, JSON.stringify(d)); } catch (e) {} }
  function srDue(){
    var now = Date.now(), sr = srLoad();
    return getMistakes().filter(function (it) { var e = sr[it.q]; return !e || e.due <= now; });
  }
  var srAddOrig = addMistake;
  addMistake = function (item) {
    srAddOrig(item);
    if (!item || !item.q) return;
    var sr = srLoad(); sr[item.q] = { box: 0, due: Date.now() }; srSave(sr);
  };
  var srRemOrig = removeMistake;
  removeMistake = function (q) {
    var sr = srLoad(), e = sr[q] || { box: 0, due: 0 };
    if (e.due && e.due > Date.now()) return;
    e.box = (e.box || 0) + 1;
    if (e.box >= SR_STEPS.length) { delete sr[q]; srSave(sr); srRemOrig(q); }
    else { e.due = Date.now() + SR_STEPS[e.box] * SR_DAY; sr[q] = e; srSave(sr); }
  };
  function srStart(){
    var list = srDue();
    if (!list.length) { alert("Nothing due right now. Come back later!"); return; }
    isSurvival = false; isMistakeMode = true;
    window.title = "Smart Revision";
    window.qs = list.slice();
    window.runQ();
  }
  function srEnsure(){
    var sv = document.getElementById("bSurvival");
    var old = document.getElementById("bMistakes");
    if (old) old.remove();
    var sb = document.getElementById("bSmartRev");
    if (!sb) { sb = document.createElement("button"); sb.type = "button"; sb.id = "bSmartRev"; sb.onclick = srStart; }
    if (sv && sv.parentNode) {
      if (sb.previousSibling !== sv) { sb.className = sv.className || "btn"; sb.style.cssText = ""; sv.parentNode.insertBefore(sb, sv.nextSibling); }
    } else if (!sb.parentNode) { sb.className = ""; sb.style.cssText = SR_FLOAT; document.body.appendChild(sb); }
    sb.textContent = "\uD83D\uDD01 Smart Revision (" + srDue().length + " due)";
  }
  setInterval(srEnsure, 1000);
  srEnsure();
'''

def patch_html(html):
    html = re.sub(r'<script id="spark-smart-revision">.*?</script>\n?', '', html, flags=re.S)
    m = re.search(r'(<script id="%s">)(.*?)(</script>)' % BLOCK_ID, html, re.S)
    if not m:
        sys.exit("Feature block not found")
    body = m.group(2)
    body = re.sub(r'\n  /\* ---- Smart Revision \(spaced repetition\) ---- \*/.*?srEnsure\(\);\n', '\n', body, flags=re.S)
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
print("live_app.js: scope fix applied")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    new_html_text = patch_html(html_text)
    open(HTML, "w", encoding="utf-8").write(new_html_text)
    print("index.html: scope fix applied")
