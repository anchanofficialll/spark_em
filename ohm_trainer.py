import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

CODE = r'''
  /* ---- Ohm's Law Trainer ---- */
  var OL_R = [100, 220, 470, 1000, 2200, 4700, 10000];
  var OL_V = [5, 6, 9, 12, 24];
  var OL_I = [1, 2, 5, 10, 20, 50];
  var OL_NAME = { V: "ವೋಲ್ಟೇಜ್", I: "ಕರೆಂಟ್", R: "ರೆಸಿಸ್ಟೆನ್ಸ್" };
  var olCur = null, olAnswered = false, olScore = 0, olTotal = 0, olLast = false;

  function olPick(a){ return a[Math.floor(Math.random() * a.length)]; }
  function olShuffle(a){ a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function olRound(v){ return Math.round(v * 100) / 100; }
  function olOhm(v){
    if (v >= 1000) return olRound(v / 1000) + " k\u03A9";
    return olRound(v) + " \u03A9";
  }
  function olFmt(kind, v){
    if (kind === "R") return olOhm(v);
    if (kind === "I") return olRound(v) + " mA";
    return olRound(v) + " V";
  }
  function olNewQ(){
    var kind = olPick(["V", "I", "R"]);
    var R = olPick(OL_R), V = olPick(OL_V), I = olPick(OL_I);
    var q = { kind: kind };
    if (kind === "V") {
      var Rv = olPick(OL_R.slice(0, 4)), Iv = olPick([1, 2, 5, 10, 20]);
      q.given = "I = " + Iv + " mA,   R = " + olOhm(Rv);
      q.formula = "V = I \u00D7 R";
      q.sub = (Iv / 1000) + " A \u00D7 " + Rv + " \u03A9";
      q.value = (Iv / 1000) * Rv;
    } else if (kind === "I") {
      q.given = "V = " + V + " V,   R = " + olOhm(R);
      q.formula = "I = V \u00F7 R";
      q.sub = V + " V \u00F7 " + R + " \u03A9";
      q.value = (V / R) * 1000;
    } else {
      q.given = "V = " + V + " V,   I = " + I + " mA";
      q.formula = "R = V \u00F7 I";
      q.sub = V + " V \u00F7 " + (I / 1000) + " A";
      q.value = V / (I / 1000);
    }
    q.text = olFmt(kind, q.value);
    var wrongs = [q.value * 2, q.value / 2, q.value * 10, q.value / 10].map(function (x) { return olFmt(kind, x); });
    wrongs = wrongs.filter(function (w, i) { return w !== q.text && wrongs.indexOf(w) === i; });
    q.options = olShuffle([q.text].concat(olShuffle(wrongs).slice(0, 3)));
    return q;
  }
  function olOverlayEl(){
    var o = document.getElementById("olOverlay");
    if (!o) {
      o = document.createElement("div"); o.id = "olOverlay";
      o.style.cssText = "position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.7);display:none;align-items:center;justify-content:center;padding:14px;box-sizing:border-box;overflow:auto";
      o.onclick = function (e) {
        var t = e.target;
        if (t.dataset && t.dataset.o !== undefined) { olAnswer(Number(t.dataset.o)); }
        else if (t.dataset && t.dataset.act === "next") { olCur = olNewQ(); olAnswered = false; olRender(); }
        else if (t.dataset && t.dataset.act === "close") { o.style.display = "none"; }
        else if (t === o) { o.style.display = "none"; }
      };
      document.body.appendChild(o);
    }
    return o;
  }
  function olRender(){
    var o = olOverlayEl();
    var q = olCur;
    var opts = q.options.map(function (txt, i) {
      var border = "#374151", bg = "#111827";
      if (olAnswered && txt === q.text) { border = "#22c55e"; bg = "#064e3b"; }
      var style = "display:block;width:100%;margin:6px 0;padding:12px;border-radius:12px;border:2px solid " + border + ";background:" + bg + ";color:#f9fafb;font-size:16px;font-weight:700;text-align:center;cursor:pointer";
      return '<button type="button" data-o="' + i + '" style="' + style + '"' + (olAnswered ? ' disabled' : '') + '>' + txt + '</button>';
    }).join("");
    var fb = "";
    if (olAnswered) {
      fb = '<div style="margin-top:10px;font-size:14px;font-weight:700">' + (olLast ? "\u2705 ಸರಿ!" : "\u274C ಸರಿ ಉತ್ತರ: " + q.text) + '</div>' +
        '<div style="font-size:13px;color:#d1d5db;margin-top:6px;line-height:1.7;background:#1f2937;border-radius:10px;padding:10px;text-align:left">' +
        q.formula + '<br>' + q.sub + ' = ' + q.text + '</div>' +
        '<button type="button" data-act="next" style="margin-top:12px;width:100%;padding:12px;border:0;border-radius:12px;background:#22c55e;color:#052e16;font-weight:800;font-size:15px">ಮುಂದೆ</button>';
    }
    o.innerHTML = '<div style="background:linear-gradient(160deg,#1f2937,#0f172a);color:#f9fafb;border-radius:18px;padding:18px;max-width:380px;width:100%;box-sizing:border-box;box-shadow:0 10px 30px rgba(0,0,0,.5);text-align:center">' +
      '<div style="font-size:18px;font-weight:800">\u26A1 ಓಮ್ ನಿಯಮ</div>' +
      '<div style="font-size:12px;color:#9ca3af;margin-top:4px">ಸ್ಕೋರ್: ' + olScore + '/' + olTotal + '</div>' +
      '<div style="font-size:20px;font-weight:800;color:#fbbf24;margin:14px 0 6px;font-family:monospace">V = I \u00D7 R &nbsp; I = V \u00F7 R &nbsp; R = V \u00F7 I</div>' +
      '<div style="font-size:14px;margin-top:8px">' + q.given + '</div>' +
      '<div style="font-size:15px;font-weight:700;margin-top:10px">Find ' + q.kind + ' (' + OL_NAME[q.kind] + ')</div>' +
      '<div style="margin-top:6px">' + opts + '</div>' + fb +
      '<button type="button" data-act="close" style="margin-top:12px;width:100%;padding:10px;border:0;border-radius:12px;background:#374151;color:#f9fafb;font-weight:700">ಮುಚ್ಚಿ</button></div>';
  }
  function olAnswer(i){
    if (olAnswered) return;
    olAnswered = true;
    olTotal++;
    olLast = olCur.options[i] === olCur.text;
    if (olLast) olScore++;
    olRender();
  }
  function olOpen(){
    var o = olOverlayEl();
    olCur = olNewQ(); olAnswered = false;
    olRender();
    o.style.display = "flex";
  }
  // Button on the home screen, placed after the Color Code button.
  function olEnsure(){
    var anchor = document.getElementById("bColorCode") || document.getElementById("bCircuit") || document.getElementById("bSmartRev") || document.getElementById("bSurvival");
    var b = document.getElementById("bOhm");
    if (!b) { b = document.createElement("button"); b.type = "button"; b.id = "bOhm"; b.className = "btn"; b.textContent = "\u26A1 Ohm's Law"; b.onclick = olOpen; }
    if (anchor && anchor.parentNode && b.previousSibling !== anchor) {
      anchor.parentNode.insertBefore(b, anchor.nextSibling);
    }
  }
  setInterval(olEnsure, 2000);
  olEnsure();
'''

def patch_html(html):
    m = re.search(r'(<script id="%s">)(.*?)(</script>)' % BLOCK_ID, html, re.S)
    if not m:
        sys.exit("Feature block not found")
    body = m.group(2)
    body = re.sub(r'\n  /\* ---- Ohm\'s Law Trainer ---- \*/.*?olEnsure\(\);\n', '\n', body, flags=re.S)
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
print("live_app.js: ohm trainer added")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    open(HTML, "w", encoding="utf-8").write(patch_html(html_text))
    print("index.html: ohm trainer added")
