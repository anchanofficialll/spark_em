import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- FORCE_TOP_BAR_START -->.*?<!-- FORCE_TOP_BAR_END -->', '', html, flags=re.S)

patch = r"""
<!-- FORCE_TOP_BAR_START -->
<style id="sparkTopStripV2">
  .sp-top-cyber {
    background: linear-gradient(135deg, #090d16 0%, #0f172a 52%, #0e7490 100%) !important;
    background-color: #0f172a !important;
    border-bottom: 2px solid #22d3ee !important;
    box-shadow: 0 4px 16px rgba(34, 211, 238, 0.25) !important;
  }
</style>
<script>
(function(){
  function applyCyberTop(){
    var roots = [document];
    try { if(window.parent && window.parent.document) roots.push(window.parent.document); } catch(e){}
    roots.forEach(function(doc){
      try{
        var nodes = doc.querySelectorAll("div, header, nav, section");
        for(var i = 0; i < nodes.length; i++){
          var el = nodes[i];
          if(el.closest && el.closest(".sp-modal, .sp-dock")) continue;
          var r = el.getBoundingClientRect();
          var cs = doc.defaultView.getComputedStyle(el);
          var bg = (cs.backgroundColor || "") + " " + (cs.backgroundImage || "") + " " + (el.getAttribute("style") || "");
          bg = bg.toLowerCase();
          var isBlue = bg.indexOf("2563eb") !== -1 || bg.indexOf("1d4ed8") !== -1 || bg.indexOf("3b82f6") !== -1
                    || bg.indexOf("37, 99, 235") !== -1 || bg.indexOf("29, 78, 216") !== -1 || bg.indexOf("59, 130, 246") !== -1;
          if(isBlue && r.top >= -20 && r.top <= 130 && r.height >= 24 && r.height <= 130 && r.width > 150){
            el.classList.add("sp-top-cyber");
            el.style.setProperty("background", "linear-gradient(135deg, #090d16 0%, #0f172a 52%, #0e7490 100%)", "important");
            el.style.setProperty("border-bottom", "2px solid #22d3ee", "important");
          }
        }
      }catch(e){}
    });
  }
  applyCyberTop();
  setInterval(applyCyberTop, 600);
})();
</script>
<!-- FORCE_TOP_BAR_END -->
"""

html = html.replace("</body>", patch + "\n</body>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Apply cyber spark color to top header strip v2" && git push')
print("⚡ TOP BAR V2 PUSHED! v=", ver)
