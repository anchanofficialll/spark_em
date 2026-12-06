import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_FULL_SCROLL_FIX_START -->.*?<!-- SPARK_FULL_SCROLL_FIX_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_EMERGENCY_SCROLL_START -->.*?<!-- SPARK_EMERGENCY_SCROLL_END -->', '', html, flags=re.S)

emergency_block = r"""
<!-- SPARK_EMERGENCY_SCROLL_START -->
<style id="sparkEmergencyScrollCss">
  html, body {
    overflow-x: hidden !important;
    overflow-y: auto !important;
    height: auto !important;
    min-height: 100vh !important;
    max-height: none !important;
    position: relative !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y !important;
  }
</style>

<script>
(function(){
  // Ensure any scrollable section or page can scroll freely
  function fixScrollNow(){
    [document.documentElement, document.body].forEach(function(el){
      if(!el) return;
      el.style.setProperty("overflow-x", "hidden", "important");
      el.style.setProperty("overflow-y", "auto", "important");
      el.style.setProperty("height", "auto", "important");
      el.style.setProperty("max-height", "none", "important");
      el.style.setProperty("touch-action", "pan-y", "important");
    });

    // If main content wrapper has fixed height and overflows, let it scroll or expand
    var nodes = document.querySelectorAll("div, section, main, article");
    for(var i = 0; i < nodes.length; i++){
      var n = nodes[i];
      if(!n || n === document.body) continue;
      var s = window.getComputedStyle(n);
      if(s.overflowY === "hidden" && n.scrollHeight > n.clientHeight + 2){
        n.style.setProperty("overflow-y", "auto", "important");
      }
    }
  }

  fixScrollNow();
  setTimeout(fixScrollNow, 300);
  setTimeout(fixScrollNow, 1200);
})();
</script>
<!-- SPARK_EMERGENCY_SCROLL_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", emergency_block + "\n</body>", 1)
else:
    html = html + emergency_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix html/body overflow-y auto and unlock overflowing containers" && git push')
print("EMERGENCY SCROLL FIX PUSHED! v=", ver)
