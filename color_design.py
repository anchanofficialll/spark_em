import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

CODE = r'''
  /* ---- Resistor Color Code ---- */
  var CC_DIG = [["Black",0],["Brown",1],["Red",2],["Orange",3],["Yellow",4],["Green",5],["Blue",6],["Violet",7],["Grey",8],["White",9]];
  var CC_MUL = [["Black",1,"x1"],["Brown",10,"x10"],["Red",100,"x100"],["Orange",1000,"x1k"],["Yellow",10000,"x10k"],["Green",100000,"x100k"],["Blue",1000000,"x1M"],["Violet",10000000,"x10M"],["Gold",0.1,"x0.1"],["Silver",0.01,"x0.01"]];
  var CC_TOL = [["Brown",1],["Red",2],["Green",0.5],["Blue",0.25],["Violet",0.1],["Grey",0.05],["Gold",5],["Silver",10]];
  var CC_HEX = { Black:"#111", Brown:"#7b4a1e", Red:"#d62828", Orange:"#f77f00", Yellow:"#fcbf49", Green:"#2a9d4b", Blue:"#1d4ed8", Violet:"#7b2cbf", Grey:"#8d99ae", White:"#f8f9fa", Gold:"#c9a227", Silver:"#c0c0c0" };
  var ccSel = { b1: "Brown", b2: "Black", b3: "Red", b4: "Gold" };

  function ccNames(list){ return list.map(function (x) { return x[0]; }); }
  function ccGet(list, name){ for (var i = 0; i < list.length; i++) { if (list[i][0] === name) return list[i]; } return list[0]; }
  function ccFmt(v){
    var u = "\u03A9", x = v;
    if (v >= 1e6) { x = v / 1e6; u = "M\u03A9"; }
    else if (v >= 1e3) { x = v / 1e3; u = "k\u03A9"; }
    x = Math.round(x * 100) / 100;
    return x + " " + u;
  }
  function ccSvg(){
    function band(x, c){ return '<rect x="' + x + '" y="34" width="12" height="52" fill="' + c + '" stroke="#222" stroke-width="0.5"/>'; }
    return '<svg viewBox="0 0 200 120" width="100%" style="max-width:300px;display:block;margin:0 auto">' +
      '<line x1="6" y1="60" x2="40" y2="60" stroke="#bbb" stroke-width="4"/>' +
      '<line x1="160" y1="60" x2="194" y2="60" stroke="#bbb" stroke-width="4"/>' +
      '<rect x="40" y="34" width="120" height="52" rx="20" fill="#e5c08a" stroke="#a16207" stroke-width="1"/>' +
      band(62, CC_HEX[ccSel.b1]) + band(84, CC_HEX[ccSel.b2]) + band(112, CC_HEX[ccSel.b3]) + band(140, CC_HEX[ccSel.b4]) +
      '</svg>';
  }
  function ccChips(key, names){
    return names.map(function (n) {
      var on = ccSel[key] === n;
      return '<button type="button" data-k="' + key + '" data-n="' + n + '" title="' + n + '" style="width:30px;height:30px;border-radius:50%;padding:0;cursor:pointer;background:' + CC_HEX[n] +
        ';border:' + (on ? '3px solid #fff' : '2px solid #4b5563') + ';box-shadow:' + (on ? '0 0 0 2px #22c55e' : 'none') + '"></button>';
    }).join("");
  }
  function ccRow(label, key, names){
    return '<div style="margin:10px 0"><div style="font-size:12px;color:#9ca3af;margin-bottom:6px">' + label + '</div>' +
      '<div style="display:flex;flex-wrap:wrap;gap:6px">' + ccChips(key, names) + '</div></div>';
  }
  function ccRender(){
    var o = document.getElementById("ccOverlay");
    var d1 = ccGet(CC_DIG, ccSel.b1)[1], d2 = ccGet(CC_DIG, ccSel.b2)[1];
    var m = ccGet(CC_MUL, ccSel.b3), t = ccGet(CC_TOL, ccSel.b4);
    var base = d1 * 10 + d2, val = base * m[1], tol = t[1];
    var lo = val * (1 - tol / 100), hi = val * (1 + tol / 100);
    o.innerHTML = '<div style="background:linear-gradient(160deg,#1f2937,#0f172a);color:#f9fafb;border-radius:18px;padding:18px;max-width:380px;width:100%;box-sizing:border-box;box-shadow:0 10px 30px rgba(0,0,0,.5)">' +
      '<div style="font-size:18px;font-weight:800;text-align:center;margin-bottom:10px">ರೆಸಿಸ್ಟರ್ ಬಣ್ಣ ಕೋಡ್</div>' +
      ccSvg() +
      '<div style="text-align:center;margin:12px 0 2px;font-size:28px;font-weight:800;color:#fbbf24">' + ccFmt(val) +
        ' <span style="font-size:16px;color:#a7f3d0">\u00B1' + tol + '%</span></div>' +
      '<div style="text-align:center;font-size:12px;color:#9ca3af">Range: ' + ccFmt(lo) + ' to ' + ccFmt(hi) + '</div>' +
      ccRow("1st digit", "b1", ccNames(CC_DIG)) +
      ccRow("2nd digit", "b2", ccNames(CC_DIG)) +
      ccRow("Multiplier", "b3", ccNames(CC_MUL)) +
      ccRow("Tolerance", "b4", ccNames(CC_TOL)) +
      '<div style="font-size:12px;color:#d1d5db;margin-top:6px;line-height:1.8;background:#1f2937;border-radius:10px;padding:10px">' +
        'Digits: ' + ccSel.b1 + ' ' + d1 + ' + ' + ccSel.b2 + ' ' + d2 + ' = ' + base + '<br>' +
        base + ' \u00D7 ' + m[2] + ' (' + ccSel.b3 + ') = ' + ccFmt(val) + '<br>' +
        'Tolerance: ' + ccSel.b4 + ' = \u00B1' + tol + '%</div>' +
      '<button id="ccClose" type="button" style="margin-top:14px;width:100%;padding:12px;border:0;border-radius:12px;background:#22c55e;color:#052e16;font-weight:800;font-size:15px">ಮುಚ್ಚಿ</button></div>';
  }
  function ccOverlayEl(){
    var o = document.getElementById("ccOverlay");
    if (!o) {
      o = document.createElement("div"); o.id = "ccOverlay";
      o.style.cssText = "position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.7);display:none;align-items:center;justify-content:center;padding:14px;box-sizing:border-box;overflow:auto";
      o.onclick = function (e) {
        var t = e.target;
        if (t.dataset && t.dataset.k) { ccSel[t.dataset.k] = t.dataset.n; ccRender(); }
        else if (t.id === "ccClose" || t === o) { o.style.display = "none"; }
      };
      document.body.appendChild(o);
    }
    return o;
  }
  function ccOpen(){
    var o = ccOverlayEl();
    ccRender();
    o.style.display = "flex";
  }
  // Button on the home screen, placed after the Circuit Symbols button.
  function ccEnsure(){
    var anchor = document.getElementById("bCircuit") || document.getElementById("bSmartRev") || document.getElementById("bSurvival");
    var b = document.getElementById("bColorCode");
    if (!b) { b = document.createElement("button"); b.type = "button"; b.id = "bColorCode"; b.className = "btn"; b.textContent = "\uD83C\uDFA8 Color Code"; b.onclick = ccOpen; }
    if (anchor && anchor.parentNode && b.previousSibling !== anchor) {
      anchor.parentNode.insertBefore(b, anchor.nextSibling);
    }
  }
  setInterval(ccEnsure, 2000);
  ccEnsure();
'''

def patch_html(html):
    m = re.search(r'(<script id="%s">)(.*?)(</script>)' % BLOCK_ID, html, re.S)
    if not m:
        sys.exit("Feature block not found")
    body = m.group(2)
    body = re.sub(r'\n  /\* ---- Resistor Color Code ---- \*/.*?ccEnsure\(\);\n', '\n', body, flags=re.S)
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
print("live_app.js: color code design applied")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    open(HTML, "w", encoding="utf-8").write(patch_html(html_text))
    print("index.html: color code design applied")
