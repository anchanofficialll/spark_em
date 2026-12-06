import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_DIRECT_TOUCH_SCROLL_START -->.*?<!-- SPARK_DIRECT_TOUCH_SCROLL_END -->', '', html, flags=re.S)

scroll_js = r"""
<!-- SPARK_DIRECT_TOUCH_SCROLL_START -->
<script>
(function(){
  var lastY = null;

  function findScrollTarget(startEl){
    var cur = startEl;
    while(cur && cur !== document.documentElement && cur !== document.body){
      if(cur.scrollHeight > cur.clientHeight + 4){
        var ov = window.getComputedStyle(cur).overflowY;
        if(ov === "auto" || ov === "scroll" || ov === "hidden" || ov === "clip"){
          return cur;
        }
      }
      cur = cur.parentElement;
    }
    if(document.scrollingElement && document.scrollingElement.scrollHeight > document.scrollingElement.clientHeight + 4){
      return document.scrollingElement;
    }
    return document.documentElement;
  }

  document.addEventListener("touchstart", function(e){
    if(e.touches && e.touches.length === 1){
      lastY = e.touches[0].clientY;
    }
  }, { passive: true, capture: true });

  document.addEventListener("touchmove", function(e){
    if(lastY === null || !e.touches || e.touches.length !== 1) return;
    var y = e.touches[0].clientY;
    var dy = lastY - y;
    lastY = y;
    if(Math.abs(dy) < 0.5) return;

    var target = findScrollTarget(e.target);
    if(target === document.documentElement || target === document.body){
      window.scrollBy(0, dy);
    } else {
      var prev = target.scrollTop;
      target.scrollTop = prev + dy;
      if(Math.abs(target.scrollTop - prev) < 0.5){
        window.scrollBy(0, dy);
      }
    }
  }, { passive: true, capture: true });

  document.addEventListener("touchend", function(){
    lastY = null;
  }, { passive: true, capture: true });
})();
</script>
<!-- SPARK_DIRECT_TOUCH_SCROLL_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", scroll_js + "\n</body>", 1)
else:
    html = html + scroll_js

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add direct touchmove vertical scroll fallback for SPARK EM" && git push')
print("DIRECT TOUCH SCROLL PUSHED! v=", ver)
