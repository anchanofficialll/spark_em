import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove previous aggressive JS scroll/hide loops that can stall touch scrolling
for pat in [
    r'<!-- SPARK_HOME_CHAPTER_SCROLL_START -->.*?<!-- SPARK_HOME_CHAPTER_SCROLL_END -->',
    r'<!-- SPARK_UNLOCK_MAIN_SCROLL_START -->.*?<!-- SPARK_UNLOCK_MAIN_SCROLL_END -->',
    r'<!-- SPARK_QUIZ_SCROLL_FIX_START -->.*?<!-- SPARK_QUIZ_SCROLL_FIX_END -->',
    r'<!-- SPARK_HIDE_OLD_CONTROLS_START -->.*?<!-- SPARK_HIDE_OLD_CONTROLS_END -->',
    r'<!-- SPARK_SAFE_SCROLL_FIX_START -->.*?<!-- SPARK_SAFE_SCROLL_FIX_END -->',
]:
    html = re.sub(pat, '', html, flags=re.S)

safe_fix = r"""
<!-- SPARK_SAFE_SCROLL_FIX_START -->
<style id="sparkSafeScrollFix">
  html, body {
    overflow-x: hidden !important;
    overflow-y: auto !important;
    height: auto !important;
    max-height: none !important;
    position: static !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
  }

  #app, .app, #root, main, .main, .container, .wrapper {
    height: auto !important;
    max-height: none !important;
    overflow-x: hidden !important;
    overflow-y: visible !important;
    touch-action: pan-y pinch-zoom !important;
  }
</style>

<script>
(function(){
  // One-time clean unlock without heavy setInterval loops that block touch scroll
  function unlockOnce(){
    var h = document.documentElement;
    var b = document.body;
    if(h){
      h.style.overflowX = "hidden";
      h.style.overflowY = "auto";
      h.style.height = "auto";
      h.style.maxHeight = "none";
      h.style.position = "static";
    }
    if(b){
      b.style.overflowX = "hidden";
      b.style.overflowY = "auto";
      b.style.height = "auto";
      b.style.maxHeight = "none";
      b.style.position = "static";
      b.style.touchAction = "pan-y pinch-zoom";
    }
  }
  if(document.readyState === "loading"){
    document.addEventListener("DOMContentLoaded", unlockOnce);
  } else {
    unlockOnce();
  }
  window.addEventListener("load", unlockOnce);
})();
</script>
<!-- SPARK_SAFE_SCROLL_FIX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", safe_fix + "\n</body>", 1)
else:
    html = html + safe_fix

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove heavy scroll-blocking loops and unlock full vertical scroll" && git push')
print("SAFE SCROLL FIX PUSHED! v=", ver)
