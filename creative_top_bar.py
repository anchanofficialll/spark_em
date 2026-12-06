import base64, json, os, re

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- CREATIVE_TOP_BAR_START -->.*?<!-- CREATIVE_TOP_BAR_END -->', '', html, flags=re.S)

style_patch = r"""
<!-- CREATIVE_TOP_BAR_START -->
<style id="sparkCreativeTopCss">
  @keyframes sparkPulseBar {
    0%, 100% { filter: brightness(1); }
    50% { filter: brightness(1.08); }
  }
  header, nav, .top-bar, .topbar, .navbar, .app-header, [class*="header"], [class*="top-bar"], [class*="topbar"] {
    background: linear-gradient(135deg, #090d16 0%, #0f172a 48%, #083344 100%) !important;
    border-bottom: 2px solid #06b6d4 !important;
    box-shadow: 0 4px 18px rgba(6, 182, 212, 0.25) !important;
    animation: sparkPulseBar 4s ease-in-out infinite;
  }
  header *, nav *, .top-bar *, .topbar *, .navbar *, .app-header * {
    color: #f8fafc !important;
  }
</style>
<script>
(function(){
  function styleTopHeader(){
    var w = window.innerWidth || 360;
    var nodes = document.querySelectorAll("div, header, nav");
    for(var i = 0; i < nodes.length; i++){
      var el = nodes[i];
      if(el.closest(".sp-modal, .sp-dock")) continue;
      var r = el.getBoundingClientRect();
      var txt = (el.textContent || "").trim();
      if(r.top >= -5 && r.top <= 10 && r.height >= 36 && r.height <= 95 && r.width >= w * 0.8 && txt.indexOf("SPARK EM") !== -1){
        el.style.setProperty("background", "linear-gradient(135deg, #090d16 0%, #0f172a 52%, #0e7490 100%)", "important");
        el.style.setProperty("border-bottom", "2px solid #22d3ee", "important");
        el.style.setProperty("box-shadow", "0 4px 16px rgba(34, 211, 238, 0.25)", "important");
      }
    }
  }
  styleTopHeader();
  setTimeout(styleTopHeader, 400);
  setTimeout(styleTopHeader, 1200);
  new MutationObserver(styleTopHeader).observe(document.body, {childList:true, subtree:true});
})();
</script>
<!-- CREATIVE_TOP_BAR_END -->
"""

html = html.replace("</body>", style_patch + "\n</body>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Creative cyber-spark gradient top header bar" && git push')
print("⚡ CREATIVE TOP BAR PUSHED!")
