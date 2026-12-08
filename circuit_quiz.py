import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

CODE = r'''
  /* ---- Circuit Symbol Quiz ---- */
  var CQ_KEY = "EMQ_CIRCUIT_BEST_V1";
  var CQ_DATA = [
    { n: "Resistor",   p: "M20 60 H60 L70 40 L85 80 L100 40 L115 80 L130 40 L140 60 H180" },
    { n: "Capacitor",  p: "M20 60 H85 M85 30 V90 M115 30 V90 M115 60 H180" },
    { n: "Inductor",   p: "M20 60 H50 a10 10 0 0 1 20 0 a10 10 0 0 1 20 0 a10 10 0 0 1 20 0 a10 10 0 0 1 20 0 H180" },
    { n: "Diode",      p: "M20 60 H85 M85 35 L115 60 L85 85 Z M115 35 V85 M115 60 H180" },
    { n: "LED",        p: "M20 60 H85 M85 35 L115 60 L85 85 Z M115 35 V85 M115 60 H180 M125 30 L145 10 M135 35 L155 15" },
    { n: "Ground",     p: "M100 20 V60 M70 60 H130 M80 75 H120 M90 90 H110" },
    { n: "Battery",    p: "M20 60 H85 M85 40 V80 M100 25 V95 M100 60 H180" },
    { n: "Switch",     p: "M20 60 H70 M130 60 H180 M70 60 L125 40" },
    { n: "Fuse",       p: "M20 60 H60 M60 45 H140 V75 H60 Z M140 60 H180" },
    { n: "Transistor", p: "M100 20 V100 M60 60 H100 M100 45 L140 20 M100 75 L140 100 M140 20 V10 M140 100 V110" },
    { n: "Lamp",       p: "M20 60 H60 M140 60 H180 M100 20 A40 40 0 1 1 99.9 20 M77 37 L123 83 M123 37 L77 83" }
  ];
  var cqQs = [], cqIdx = 0, cqScore = 0;

  function cqShuffle(a){ a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function cqSvg(p){
    return '<svg viewBox="0 0 200 120" width="260" height="156" style="background:#fff;border-radius:12px"><path d="' + p + '" fill="none" stroke="#111" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  }
  function cqBest(){ try { return Number(localStorage.getItem(CQ_KEY)) || 0; } catch (e) { return 0; } }
  function cqOverlay(){
    var o = document.getElementById("cqOverlay");
    if (!o) {
      o = document.createElement("div"); o.id = "cqOverlay";
      o.style.cssText = "position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;padding:16px;box-sizing:border-box";
      document.body.appendChild(o);
    }
    return o;
  }
  function cqStart(){
    cqQs = cqShuffle(CQ_DATA).slice(0, 10);
    cqIdx = 0; cqScore = 0;
    cqRender();
  }
  function cqRender(){
    var o = cqOverlay();
    o.style.display = "flex";
    var card = '<div style="background:#fff;color:#111;border-radius:16px;padding:18px;max-width:340px;width:100%;text-align:center">';
    if (cqIdx >= cqQs.length) {
      var best = cqBest();
      if (cqScore > best) { best = cqScore; try { localStorage.setItem(CQ_KEY, String(best)); } catch (e) {} }
      o.innerHTML = card + '<div style="font-size:20px;font-weight:700;margin-bottom:10px">ಫಲಿತಾಂಶ: ' + cqScore + '/' + cqQs.length + '</div>' +
        '<div style="margin-bottom:14px">Best: ' + best + '/' + cqQs.length + '</div>' +
        '<button id="cqAgain" class="btn" style="margin:4px">ಮತ್ತೆ ಆಡಿ</button>' +
        '<button id="cqClose" class="btn2" style="margin:4px">ಮುಚ್ಚಿ</button></div>';
    } else {
      var q = cqQs[cqIdx];
      var others = CQ_DATA.filter(function (x) { return x.n !== q.n; });
      var opts = cqShuffle([q.n].concat(cqShuffle(others).slice(0, 3).map(function (x) { return x.n; })));
      o.innerHTML = card + '<div style="font-weight:700;margin-bottom:8px">ಪ್ರಶ್ನೆ ' + (cqIdx + 1) + '/' + cqQs.length + ' · ಸ್ಕೋರ್ ' + cqScore + '</div>' +
        cqSvg(q.p) + '<div style="margin:10px 0;font-weight:600">ಈ ಚಿಹ್ನೆ ಯಾವ ಘಟಕ?</div>' +
        '<div id="cqOpts"></div><div id="cqFb" style="min-height:24px;margin-top:8px;font-weight:700"></div>' +
        '<button id="cqClose" class="btn2" style="margin-top:8px">ಮುಚ್ಚಿ</button></div>';
      var box = document.getElementById("cqOpts");
      opts.forEach(function (name) {
        var b = document.createElement("button");
        b.type = "button"; b.className = "btn"; b.textContent = name;
        b.style.cssText = "display:block;width:100%;margin:6px 0";
        b.onclick = function () { cqAnswer(name, q); };
        box.appendChild(b);
      });
    }
    var again = document.getElementById("cqAgain");
    if (again) again.onclick = cqStart;
    document.getElementById("cqClose").onclick = function () { o.style.display = "none"; };
  }
  function cqAnswer(name, q){
    var fb = document.getElementById("cqFb");
    if (!fb || fb.dataset.done) return;
    fb.dataset.done = "1";
    if (name === q.n) { cqScore++; fb.textContent = "✅ ಸರಿ!"; }
    else { fb.textContent = "❌ ಸರಿ ಉತ್ತರ: " + q.n; }
    setTimeout(function () { cqIdx++; cqRender(); }, 900);
  }
  // Button on the home screen, placed after Smart Revision (or Survival if Smart is missing).
  function cqEnsure(){
    var anchor = document.getElementById("bSmartRev") || document.getElementById("bSurvival");
    var b = document.getElementById("bCircuit");
    if (!b) { b = document.createElement("button"); b.type = "button"; b.id = "bCircuit"; b.className = "btn"; b.onclick = cqStart; }
    if (anchor && anchor.parentNode && b.previousSibling !== anchor) {
      anchor.parentNode.insertBefore(b, anchor.nextSibling);
    }
    var best = cqBest();
    b.textContent = "\u26A1 Circuit Symbols" + (best ? " (Best: " + best + "/10)" : "");
  }
  setInterval(cqEnsure, 1000);
  cqEnsure();
'''

def patch_html(html):
    m = re.search(r'(<script id="%s">)(.*?)(</script>)' % BLOCK_ID, html, re.S)
    if not m:
        sys.exit("Feature block not found")
    body = m.group(2)
    body = re.sub(r'\n  /\* ---- Circuit Symbol Quiz ---- \*/.*?cqEnsure\(\);\n', '\n', body, flags=re.S)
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
print("live_app.js: circuit quiz added")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    open(HTML, "w", encoding="utf-8").write(patch_html(html_text))
    print("index.html: circuit quiz added")
