import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

# 1. Remove previous scroll blocks cleanly
html = re.sub(r'<!-- SPARK_EMERGENCY_SCROLL_START -->.*?<!-- SPARK_EMERGENCY_SCROLL_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_HARD_UNBLOCK_START -->.*?<!-- SPARK_HARD_UNBLOCK_END -->', '', html, flags=re.S)

# 2. Directly neutralize hidden vertical overflow and 100vh viewport locks in CSS
html = re.sub(r'overflow-y\s*:\s*(hidden|clip)\s*;?', 'overflow-y: auto;', html, flags=re.I)
html = re.sub(r'overflow\s*:\s*hidden\s*;?', 'overflow-x: hidden; overflow-y: auto;', html, flags=re.I)
html = re.sub(r'(max-height\s*:\s*)100(vh|dvh)\s*;?', r'\1none;', html, flags=re.I)
html = re.sub(r'touch-action\s*:\s*none\s*;?', 'touch-action: pan-y;', html, flags=re.I)

unblock_code = r"""
<!-- SPARK_HARD_UNBLOCK_START -->
<style id="sparkHardUnblockCss">
  html, body {
    overflow-x: hidden !important;
    overflow-y: scroll !important;
    height: auto !important;
    min-height: 100% !important;
    max-height: none !important;
    position: relative !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y !important;
  }
</style>

<script>
(function(){
  function hardUnlockAll(){
    try {
      var h = document.documentElement;
      var b = document.body;
      if(h){
        h.style.setProperty("overflow-x", "hidden", "important");
        h.style.setProperty("overflow-y", "scroll", "important");
        h.style.setProperty("height", "auto", "important");
        h.style.setProperty("max-height", "none", "important");
        h.style.setProperty("position", "relative", "important");
        h.style.setProperty("touch-action", "pan-y", "important");
      }
      if(b){
        b.style.setProperty("overflow-x", "hidden", "important");
        b.style.setProperty("overflow-y", "scroll", "important");
        b.style.setProperty("height", "auto", "important");
        b.style.setProperty("max-height", "none", "important");
        b.style.setProperty("position", "relative", "important");
        b.style.setProperty("touch-action", "pan-y", "important");
      }

      var all = document.querySelectorAll("*");
      for(var i = 0; i < all.length; i++){
        var el = all[i];
        if(!el || el === h || el === b) continue;
        var cs = window.getComputedStyle(el);
        if(cs.overflowY === "hidden" || cs.overflowY === "clip"){
          el.style.setProperty("overflow-y", "auto", "important");
        }
        if(cs.maxHeight && cs.maxHeight !== "none" && el.scrollHeight > el.clientHeight + 2){
          el.style.setProperty("max-height", "none", "important");
        }
        if(cs.touchAction === "none"){
          el.style.setProperty("touch-action", "pan-y", "important");
        }
      }
    } catch(e){}
  }

  hardUnlockAll();
  setTimeout(hardUnlockAll, 250);
  setTimeout(hardUnlockAll, 900);
  setTimeout(hardUnlockAll, 2000);
})();
</script>
<!-- SPARK_HARD_UNBLOCK_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", unblock_code + "\n</body>", 1)
else:
    html = html + unblock_code

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Hard unblock scroll across CSS and DOM elements" && git push')
print("HARD SCROLL UNBLOCK PUSHED! v=", ver)
