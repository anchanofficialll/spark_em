import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_KILL_SYMBOL_V2_START -->.*?<!-- SPARK_KILL_SYMBOL_V2_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_REMOVE_TIGER_START -->.*?<!-- SPARK_REMOVE_TIGER_END -->', '', html, flags=re.S)

tiger_remove_block = r"""
<!-- SPARK_REMOVE_TIGER_START -->
<style id="sparkRemoveTigerCss">
  [id*="tiger" i], [class*="tiger" i] {
    display: none !important;
    visibility: hidden !important;
  }
</style>

<script>
(function(){
  function removeTigerBadge(){
    try {
      var all = Array.prototype.slice.call(document.querySelectorAll("*"));
      for(var i = 0; i < all.length; i++){
        var el = all[i];
        if(!el || el === document.documentElement || el === document.body) continue;
        if(el.tagName === "SCRIPT" || el.tagName === "STYLE" || el.tagName === "HTML" || el.tagName === "BODY") continue;

        var idcls = ((el.id || "") + " " + (el.className || "") + " " + (el.getAttribute("alt") || "") + " " + (el.getAttribute("aria-label") || "")).toLowerCase();
        var txt = (el.innerText || "").trim().toLowerCase();

        // Protect Profile button & top controls
        if(txt.indexOf("profile") !== -1 || txt.indexOf("light") !== -1 || txt.indexOf("sound") !== -1) continue;
        if(idcls.indexOf("profile") !== -1 || idcls.indexOf("sound") !== -1 || idcls.indexOf("theme") !== -1) continue;

        var hasTigerRef = (idcls.indexOf("tiger") !== -1 || txt.indexOf("tiger") !== -1);
        var r = el.getBoundingClientRect();
        var st = window.getComputedStyle(el);

        // Bottom-left circular/square floating badge check
        var isFloating = (st.position === "fixed" || st.position === "absolute");
        var isBottomLeft = (r.left >= -10 && r.left < window.innerWidth * 0.45 && r.top > window.innerHeight * 0.72);
        var isBadgeSize = (r.width >= 20 && r.width <= 140 && r.height >= 20 && r.height <= 140);

        if(hasTigerRef || (isFloating && isBottomLeft && isBadgeSize && txt.length <= 3)){
          if(el.parentNode){
            el.parentNode.removeChild(el);
          } else {
            el.style.setProperty("display", "none", "important");
          }
        }
      }
    } catch(e){}
  }

  removeTigerBadge();
  setTimeout(removeTigerBadge, 200);
  setTimeout(removeTigerBadge, 800);
  setInterval(removeTigerBadge, 2000);
})();
</script>
<!-- SPARK_REMOVE_TIGER_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", tiger_remove_block + "\n</body>", 1)
else:
    html = html + tiger_remove_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove tiger badge symbol from SPARK EM app" && git push')
print("TIGER SYMBOL REMOVED & PUSHED! v=", ver)
