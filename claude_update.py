cd ~/spark_em && cat > smart_revision.py <<'PYEOF'
import base64, os, re, shutil, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
MARK = "spark-smart-revision"

JS = r'''
(function () {
  var SR_KEY = "EMQ_SMART_REVISION_V1";
  var DAY = 86400000;
  // Days to wait after box 1 and box 2. Box 3 (three correct spaced answers) = mastered.
  var STEPS = [0, 1, 3];

  function loadSR() {
    try { return JSON.parse(localStorage.getItem(SR_KEY) || "{}") || {}; }
    catch (e) { return {}; }
  }
  function saveSR(d) {
    try { localStorage.setItem(SR_KEY, JSON.stringify(d)); } catch (e) {}
  }
  function bank() {
    return typeof window.getMistakes === "function" ? window.getMistakes() : [];
  }
  function dueItems() {
    var now = Date.now(), sr = loadSR();
    return bank().filter(function (it) {
      var e = sr[it.q];
      return !e || e.due <= now;
    });
  }

  // Wrong answer: add to bank (original), and reset its schedule to "review now".
  var origAdd = window.addMistake;
  window.addMistake = function (item) {
    if (typeof origAdd === "function") origAdd(item);
    if (!item || !item.q) return;
    var sr = loadSR();
    sr[item.q] = { box: 0, due: Date.now() };
    saveSR(sr);
  };

  // Correct answer in mistake mode: move up one box, only if the item was due.
  // It leaves the bank only after it reaches the final box.
  var origRemove = window.removeMistake;
  window.removeMistake = function (q) {
    var sr = loadSR();
    var e = sr[q] || { box: 0, due: 0 };
    if (e.due && e.due > Date.now()) return; // not due yet, do not count it
    e.box = (e.box || 0) + 1;
    if (e.box >= STEPS.length) {
      delete sr[q];
      saveSR(sr);
      if (typeof origRemove === "function") origRemove(q);
    } else {
      e.due = Date.now() + STEPS[e.box] * DAY;
      sr[q] = e;
      saveSR(sr);
    }
  };

  // Button next to "Revise Mistakes". Re-added if the home screen re-renders.
  function ensureButton() {
    var mb = document.getElementById("bMistakes");
    if (!mb || !mb.parentNode) return;
    var sb = document.getElementById("bSmartRev");
    if (!sb) {
      sb = document.createElement("button");
      sb.type = "button";
      sb.id = "bSmartRev";
      sb.className = mb.className || "btn";
      sb.onclick = function () {
        var list = dueItems();
        if (!list.length) {
          alert("Nothing due right now. Come back later!");
          return;
        }
        window.isSurvival = false;
        window.isMistakeMode = true;
        window.title = "Smart Revision";
        window.qs = list.slice();
        window.runQ();
      };
      mb.parentNode.insertBefore(sb, mb.nextSibling);
    }
    sb.textContent = "\uD83D\uDD01 Smart Revision (" + dueItems().length + " due)";
  }

  setInterval(ensureButton, 1500);
  ensureButton();
})();
'''

def patch_html(html):
    if MARK in html:
        return html, False
    snippet = '<script id="%s">%s</script>\n' % (MARK, JS)
    idx = html.rfind("</body>")
    if idx == -1:
        idx = html.rfind("</html>")
    if idx == -1:
        return html + snippet, True
    return html[:idx] + snippet + html[idx:], True

# 1) live_app.js: the app page is stored base64-encoded inside window.__sparkBoot("...")
if not os.path.exists(LIVE):
    sys.exit("Not found: " + LIVE)
text = open(LIVE, encoding="utf-8").read()
m = re.search(r'window\.__sparkBoot\("([^"]+)"\)', text)
if not m:
    sys.exit("Could not find __sparkBoot payload in live_app.js")
decoded = base64.b64decode(m.group(1)).decode("utf-8")
new_html, changed = patch_html(decoded)
if changed:
    shutil.copy(LIVE, LIVE + ".bak")
    new_b64 = base64.b64encode(new_html.encode("utf-8")).decode("ascii")
    text = text[:m.start(1)] + new_b64 + text[m.end(1):]
    open(LIVE, "w", encoding="utf-8").write(text)
    print("live_app.js: Smart Revision added (backup: live_app.js.bak)")
else:
    print("live_app.js: already patched, skipped")

# 2) index.html: keep the plain copy in sync too
if os.path.exists(HTML):
    h = open(HTML, encoding="utf-8").read()
    new_h, changed = patch_html(h)
    if changed:
        shutil.copy(HTML, HTML + ".bak")
        open(HTML, "w", encoding="utf-8").write(new_h)
        print("index.html: Smart Revision added (backup: index.html.bak)")
    else:
        print("index.html: already patched, skipped")
PYEOF
python smart_revision.py && git add . && git commit -m "Update" && git push
