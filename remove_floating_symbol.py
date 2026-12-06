import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_REMOVE_SYMBOL_START -->.*?<!-- SPARK_REMOVE_SYMBOL_END -->', '', html, flags=re.S)

remove_symbol_block = r"""
<!-- SPARK_REMOVE_SYMBOL_START -->
<style id="sparkRemoveSymbolCss">
  /* Hide stray floating bottom-left sticker/icon badges while keeping Profile & app UI intact */
  [class*="sticker" i], [id*="sticker" i],
  [class*="floating-badge" i], [id*="floatingBadge" i],
  [class*="mascot" i], [id*="mascot" i] {
    display: none !important;
    visibility: hidden !important;
  }
</style>

<script>
(function(){
  function removeStrayBottomLeftSymbol(){
    var nodes = document.querySelectorAll("div, button, a, span, img, svg");
    for(var i = 0; i < nodes.length; i++){
      var el = nodes[i];
      if(!el || el === document.body || el === document.documentElement) continue;
      if(el.closest && el.closest("#spProfileFab, [id*='profile' i], [class*='profile' i], nav")) continue;

      var st = window.getComputedStyle(el);
      var r = el.getBoundingClientRect();

      // Target small/medium floating badge sitting at bottom-left corner
      var isFixedOrAbs = (st.position === "fixed" || st.position === "absolute");
      var isBottomLeft = (r.left >= 0 && r.left < window.innerWidth * 0.45 && r.top > window.innerHeight * 0.78);
      var isBadgeSize = (r.width > 16 && r.width <= 130 && r.height > 16 && r.height <= 130);
      var txt = (el.innerText || "").trim();

      if(isFixedOrAbs && isBottomLeft && isBadgeSize && !/profile/i.test(txt)){
        el.style.setProperty("display", "none", "important");
        el.style.setProperty("visibility", "hidden", "important");
        el.style.setProperty("pointer-events", "none", "important");
      }
    }
  }

  removeStrayBottomLeftSymbol();
  setTimeout(removeStrayBottomLeftSymbol, 400);
  setTimeout(removeStrayBottomLeftSymbol, 1200);
})();
</script>
<!-- SPARK_REMOVE_SYMBOL_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", remove_symbol_block + "\n</body>", 1)
else:
    html = html + remove_symbol_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove floating bottom-left symbol badge" && git push')
print("FLOATING SYMBOL REMOVED & PUSHED! v=", ver)
