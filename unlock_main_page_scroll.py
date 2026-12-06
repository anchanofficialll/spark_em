import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_UNLOCK_MAIN_SCROLL_START -->.*?<!-- SPARK_UNLOCK_MAIN_SCROLL_END -->', '', html, flags=re.S)

unlock_block = r"""
<!-- SPARK_UNLOCK_MAIN_SCROLL_START -->
<style id="sparkUnlockMainScrollCss">
  html {
    height: auto !important;
    min-height: 100% !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
    position: static !important;
  }

  body {
    height: auto !important;
    min-height: 100% !important;
    max-height: none !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
    position: relative !important;
  }

  /* Ensure closed modals/backdrops never intercept touch or block scrolling */
  [id*="Backdrop"]:not(.open),
  [id*="backdrop"]:not(.open),
  [id*="Modal"]:not(.open),
  [id*="modal"]:not(.open),
  [id*="Drawer"]:not(.open),
  [id*="drawer"]:not(.open) {
    pointer-events: none !important;
  }
</style>

<script>
(function(){
  function forceUnlockScroll(){
    var root = document.documentElement;
    var body = document.body;
    if(root){
      root.style.setProperty("overflow-y", "auto", "important");
      root.style.setProperty("overflow-x", "hidden", "important");
      root.style.setProperty("height", "auto", "important");
      root.style.setProperty("position", "static", "important");
    }
    if(body){
      body.style.setProperty("overflow-y", "auto", "important");
      body.style.setProperty("overflow-x", "hidden", "important");
      body.style.setProperty("height", "auto", "important");
      body.style.setProperty("max-height", "none", "important");
      body.style.setProperty("position", "relative", "important");
      body.style.setProperty("touch-action", "pan-y pinch-zoom", "important");
    }

    // If any wrapper locks overflow:hidden while content overflows, allow scroll
    document.querySelectorAll("div, section, main, article").forEach(function(el){
      if(!el || el === body) return;
      var st = window.getComputedStyle(el);
      if(st.position === "fixed"){
        var r = el.getBoundingClientRect();
        var isFullScreen = r.width >= window.innerWidth * 0.95 && r.height >= window.innerHeight * 0.95;
        var hasOpenClass = el.classList.contains("open") || el.classList.contains("active") || el.classList.contains("show");
        var txt = (el.innerText || "").trim();
        if(isFullScreen && !hasOpenClass && txt.length === 0){
          el.style.setProperty("pointer-events", "none", "important");
          el.style.setProperty("display", "none", "important");
        }
      }
    });
  }

  forceUnlockScroll();
  setInterval(forceUnlockScroll, 1000);
})();
</script>
<!-- SPARK_UNLOCK_MAIN_SCROLL_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", unlock_block + "\n</body>", 1)
else:
    html = html + unlock_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Unlock main page vertical scroll and clear blocking full-screen layers" && git push')
print("MAIN SCROLL UNLOCKED & PUSHED! v=", ver)
