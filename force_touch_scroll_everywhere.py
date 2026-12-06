import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

for pat in [
    r'<!-- SPARK_SAFE_SCROLL_FIX_START -->.*?<!-- SPARK_SAFE_SCROLL_FIX_END -->',
    r'<!-- SPARK_FORCE_SCROLL_V2_START -->.*?<!-- SPARK_FORCE_SCROLL_V2_END -->',
]:
    html = re.sub(pat, '', html, flags=re.S)

fix_v2 = r"""
<!-- SPARK_FORCE_SCROLL_V2_START -->
<style id="sparkForceScrollV2Css">
  html, body {
    overflow-x: hidden !important;
    overflow-y: scroll !important;
    min-height: 100% !important;
    max-width: 100vw !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
  }

  div, section, main, article, aside, ul, ol {
    touch-action: pan-y pinch-zoom !important;
    -webkit-overflow-scrolling: touch !important;
  }
</style>

<script>
(function(){
  // Allow vertical touch scrolling on document and any overflowing container
  function enableScrolling(){
    var docEl = document.documentElement;
    var body = document.body;
    if(docEl){
      docEl.style.setProperty("overflow-x", "hidden", "important");
      docEl.style.setProperty("overflow-y", "auto", "important");
      docEl.style.setProperty("touch-action", "pan-y pinch-zoom", "important");
    }
    if(body){
      body.style.setProperty("overflow-x", "hidden", "important");
      body.style.setProperty("overflow-y", "auto", "important");
      body.style.setProperty("max-height", "none", "important");
      body.style.setProperty("touch-action", "pan-y pinch-zoom", "important");
    }

    var els = document.querySelectorAll("div, section, main, article, ul, ol");
    for(var i = 0; i < els.length; i++){
      var el = els[i];
      if(!el || el === body || el === docEl) continue;
      var cs = window.getComputedStyle(el);
      if(cs.overflowY === "hidden" || cs.overflowY === "clip"){
        if(el.scrollHeight > el.clientHeight + 4){
          el.style.setProperty("overflow-y", "auto", "important");
        }
      }
      if(cs.maxHeight && cs.maxHeight !== "none" && parseInt(cs.maxHeight, 10) < 400){
        if(el.scrollHeight > el.clientHeight + 10){
          el.style.setProperty("max-height", "none", "important");
        }
      }
    }
  }

  // Fallback manual vertical scroll if native touch drag is intercepted by an inner handler
  var lastY = null;
  window.addEventListener("touchstart", function(e){
    if(e.touches && e.touches.length === 1){
      lastY = e.touches[0].clientY;
    }
  }, { passive: true, capture: true });

  window.addEventListener("touchmove", function(e){
    if(lastY === null || !e.touches || e.touches.length !== 1) return;
    var curY = e.touches[0].clientY;
    var dy = lastY - curY;
    lastY = curY;
    if(Math.abs(dy) < 1) return;

    // If page/container is not scrolling naturally, nudge scrollTop smoothly
    var beforeTop = window.scrollY || document.documentElement.scrollTop || document.body.scrollTop || 0;
    setTimeout(function(){
      var afterTop = window.scrollY || document.documentElement.scrollTop || document.body.scrollTop || 0;
      if(Math.abs(afterTop - beforeTop) < 1){
        window.scrollBy(0, dy);
        // Also scroll largest overflowing container if window itself isn't scrolling
        var best = null, bestDiff = 0;
        document.querySelectorAll("div, section, main").forEach(function(d){
          var diff = d.scrollHeight - d.clientHeight;
          if(diff > bestDiff && d.clientHeight > 120){
            bestDiff = diff;
            best = d;
          }
        });
        if(best) best.scrollTop += dy;
      }
    }, 0);
  }, { passive: true, capture: true });

  if(document.readyState === "loading"){
    document.addEventListener("DOMContentLoaded", enableScrolling);
  } else {
    enableScrolling();
  }
  window.addEventListener("load", enableScrolling);
  setTimeout(enableScrolling, 600);
})();
</script>
<!-- SPARK_FORCE_SCROLL_V2_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", fix_v2 + "\n</body>", 1)
else:
    html = html + fix_v2

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Force touch vertical scroll across document and overflowing containers" && git push')
print("FORCE TOUCH SCROLL V2 PUSHED! v=", ver)
