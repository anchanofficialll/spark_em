import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- FORCE_TOP_BAR_START -->.*?<!-- FORCE_TOP_BAR_END -->', '', html, flags=re.S)

force_patch = r"""
<!-- FORCE_TOP_BAR_START -->
<style id="sparkForceTopStyle">
  [style*="background:#2563eb"],
  [style*="background: #2563eb"],
  [style*="background-color:#2563eb"],
  [style*="background-color: #2563eb"],
  [style*="background:#1d4ed8"],
  [style*="background: #1d4ed8"],
  [style*="background-color:#1d4ed8"],
  [style*="background-color: #1d4ed8"],
  [style*="rgb(37, 99, 235)"],
  [style*="rgb(29, 78, 216)"] {
    background: linear-gradient(135deg, #090d16 0%, #0f172a 52%, #0e7490 100%) !important;
    background-color: #0f172a !important;
    border-bottom: 2px solid #22d3ee !important;
  }
</style>
<script>
(function(){
  function repaintBlueBars(){
    var targets = ["2563eb", "1d4ed8", "3b82f6", "37, 99, 235", "29, 78, 216", "59, 130, 246"];
    var all = document.querySelectorAll("*");
    for(var i = 0; i < all.length; i++){
      var el = all[i];
      if(el.closest(".sp-modal, .sp-dock")) continue;
      var st = el.getAttribute("style") || "";
      var cs = "";
      try { cs = (window.getComputedStyle(el).backgroundColor || "") + " " + (window.getComputedStyle(el).backgroundImage || ""); } catch(e){}
      var combined = (st + " " + cs).toLowerCase();
      var hit = false;
      for(var k = 0; k < targets.length; k++){
        if(combined.indexOf(targets[k]) !== -1){ hit = true; break; }
      }
      if(hit){
        var r = el.getBoundingClientRect();
        if(r.top < 140 && r.height >= 24 && r.height <= 140 && r.width > 120){
          el.style.setProperty("background", "linear-gradient(135deg, #090d16 0%, #0f172a 52%, #0e7490 100%)", "important");
          el.style.setProperty("border-bottom", "2px solid #22d3ee", "important");
        }
      }
    }
  }
  repaintBlueBars();
  setInterval(repaintBlueBars, 700);
  new MutationObserver(repaintBlueBars).observe(document.documentElement, {childList:true, subtree:true, attributes:true});
})();
</script>
<!-- FORCE_TOP_BAR_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", force_patch + "\n</body>", 1)
else:
    html = html + force_patch

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Force repaint top blue bar with cyber spark gradient" && git push')
print("⚡ FORCE TOP BAR PUSHED! v=", ver)
