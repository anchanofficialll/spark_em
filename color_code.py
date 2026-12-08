import base64, os, re, sys

ROOT = os.path.expanduser(os.environ.get("SPARK_ROOT", "~/spark_em"))
LIVE = os.path.join(ROOT, "live_app.js")
HTML = os.path.join(ROOT, "index.html")
BLOCK_ID = "emq-all-features-pack"

CODE = r'''
  /* ---- Resistor Color Code ---- */
  var CC_DIG = { Black: 0, Brown: 1, Red: 2, Orange: 3, Yellow: 4, Green: 5, Blue: 6, Violet: 7, Grey: 8, White: 9 };
  var CC_MUL = { Black: 1, Brown: 10, Red: 100, Orange: 1000, Yellow: 10000, Green: 100000, Blue: 1000000, Violet: 10000000, Gold: 0.1, Silver: 0.01 };
  var CC_TOL = { Brown: 1, Red: 2, Green: 0.5, Blue: 0.25, Violet: 0.1, Grey: 0.05, Gold: 5, Silver: 10 };
  var CC_SWATCH = { Black: "#000", Brown: "#7b4a1e", Red: "#d62828", Orange: "#f77f00", Yellow: "#fcbf49", Green: "#2a9d4b", Blue: "#1d4ed8", Violet: "#7b2cbf", Grey: "#8d99ae", White: "#ffffff", Gold: "#c9a227", Silver: "#c0c0c0" };

  function ccFmt(v){
    var u = "\u03A9", x = v;
    if (v >= 1e6) { x = v / 1e6; u = "M\u03A9"; }
    else if (v >= 1e3) { x = v / 1e3; u = "k\u03A9"; }
    x = Math.round(x * 100) / 100;
    return x + " " + u;
  }
  function ccOpts(map, def){
    return Object.keys(map).map(function (k) {
      return '<option value="' + k + '"' + (k === def ? ' selected' : '') + '>' + k + '</option>';
    }).join("");
  }
  function ccRow(label, id, opts){
    return '<div style="display:flex;align-items:center;justify-content:space-between;margin:8px 0;gap:8px">' +
      '<span style="font-weight:600;text-align:left">' + label + '</span>' +
      '<select id="' + id + '" style="flex:1;max-width:60%;padding:6px;border-radius:8px">' + opts + '</select></div>';
  }
  function ccCalc(){
    var d1 = CC_DIG[document.getElementById("ccB1").value];
    var d2 = CC_DIG[document.getElementById("ccB2").value];
    var mName = document.getElementById("ccB3").value;
    var tName = document.getElementById("ccB4").value;
    var mult = CC_MUL[mName], tol = CC_TOL[tName];
    var base = d1 * 10 + d2;
    var val = base * mult;
    var lo = val * (1 - tol / 100), hi = val * (1 + tol / 100);
    var res = document.getElementById("ccRes");
    res.innerHTML =
      '<div style="font-size:20px;font-weight:800;margin-top:6px">' + ccFmt(val) + ' \u00B1' + tol + '%</div>' +
      '<div style="font-size:13px;margin-top:4px">Range: ' + ccFmt(lo) + ' to ' + ccFmt(hi) + '</div>' +
      '<div style="text-align:left;font-size:13px;margin-top:10px;line-height:1.6">' +
      '1st band: ' + document.getElementById("ccB1").value + ' = ' + d1 + '<br>' +
      '2nd band: ' + document.getElementById("ccB2").value + ' = ' + d2 + '<br>' +
      'Digits: ' + d1 + d2 + ' = ' + base + '<br>' +
      '3rd band (multiplier): ' + mName + ' = \u00D7' + mult + '<br>' +
      base + ' \u00D7 ' + mult + ' = ' + val + ' \u03A9<br>' +
      '4th band (tolerance): ' + tName + ' = \u00B1' + tol + '%</div>';
  }
  function ccOpen(){
    var o = document.getElementById("ccOverlay");
    if (!o) {
      o = document.createElement("div"); o.id = "ccOverlay";
      o.style.cssText = "position:fixed;inset:0;z-index:10000;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;overflow:auto";
      document.body.appendChild(o);
    }
    o.innerHTML = '<div style="background:#fff;color:#111;border-radius:16px;padding:18px;max-width:360px;width:100%;box-sizing:border-box">' +
      '<div style="font-size:18px;font-weight:800;text-align:center">\uD83C\uDFA8 Resistor Color Code</div>' +
      ccRow("1st band", "ccB1", ccOpts(CC_DIG, "Brown")) +
      ccRow("2nd band", "ccB2", ccOpts(CC_DIG, "Black")) +
      ccRow("3rd band (multiplier)", "ccB3", ccOpts(CC_MUL, "Red")) +
      ccRow("4th band (tolerance)", "ccB4", ccOpts(CC_TOL, "Gold")) +
      '<div id="ccRes" style="text-align:center;margin-top:10px"></div>' +
      '<button id="ccClose" class="btn2" style="margin-top:14px;width:100%">ಮುಚ್ಚಿ</button></div>';
    ["ccB1", "ccB2", "ccB3", "ccB4"].forEach(function (id) {
      document.getElementById(id).onchange = ccCalc;
    });
    document.getElementById("ccClose").onclick = function () { o.style.display = "none"; };
    o.style.display = "flex";
    ccCalc();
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
print("live_app.js: color code added")

if os.path.exists(HTML):
    html_text = open(HTML, encoding="utf-8").read()
    open(HTML, "w", encoding="utf-8").write(patch_html(html_text))
    print("index.html: color code added")
