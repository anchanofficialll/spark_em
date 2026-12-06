import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

for pat in [
    r'<!-- SPARK_FORCE_SCROLL_V2_START -->.*?<!-- SPARK_FORCE_SCROLL_V2_END -->',
    r'<!-- SPARK_120HZ_SMOOTH_START -->.*?<!-- SPARK_120HZ_SMOOTH_END -->',
]:
    html = re.sub(pat, '', html, flags=re.S)

smooth_120hz = r"""
<!-- SPARK_120HZ_SMOOTH_START -->
<style id="spark120HzSmoothCss">
  html, body {
    overflow-x: hidden !important;
    overflow-y: auto !important;
    min-height: 100% !important;
    max-width: 100vw !important;
    scroll-behavior: auto !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
  }

  /* Keep scrolling & card interactions GPU-friendly for 120Hz displays */
  body, main, section, div, ul, ol, button, a {
    touch-action: pan-y pinch-zoom !important;
    -webkit-tap-highlight-color: transparent;
  }

  button, a, [role="button"], .card, [class*="card" i], [class*="option" i] {
    transform: translateZ(0);
    backface-visibility: hidden;
  }
</style>

<script>
(function(){
  var rafId = null;
  var pendingDy = 0;
  var lastTouchY = null;

  function apply120HzScroll(){
    rafId = null;
    if(Math.abs(pendingDy) < 0.25){
      pendingDy = 0;
      return;
    }
    var step = pendingDy;
    pendingDy = 0;

    var beforeY = window.scrollY || document.documentElement.scrollTop || document.body.scrollTop || 0;
    window.scrollBy(0, step);

    // If outer window isn't scrolling, drive the largest overflowing container smoothly on rAF
    var afterY = window.scrollY || document.documentElement.scrollTop || document.body.scrollTop || 0;
    if(Math.abs(afterY - beforeY) < 0.5){
      var bestEl = null;
      var bestOverflow = 0;
      var containers = document.querySelectorAll("div, section, main, ul, ol");
      for(var i = 0; i < containers.length; i++){
        var el = containers[i];
        var diff = el.scrollHeight - el.clientHeight;
        if(diff > bestOverflow && el.clientHeight > 120){
          bestOverflow = diff;
          bestEl = el;
        }
      }
      if(bestEl){
        bestEl.scrollTop += step;
      }
    }
  }

  function queueFrameScroll(dy){
    pendingDy += dy;
    if(rafId === null){
      rafId = (window.requestAnimationFrame || function(cb){ return setTimeout(cb, 8); })(apply120HzScroll);
    }
  }

  window.addEventListener("touchstart", function(e){
    if(e.touches && e.touches.length === 1){
      lastTouchY = e.touches[0].clientY;
    }
  }, { passive: true, capture: true });

  window.addEventListener("touchmove", function(e){
    if(lastTouchY === null || !e.touches || e.touches.length !== 1) return;
    var curY = e.touches[0].clientY;
    var dy = lastTouchY - curY;
    lastTouchY = curY;
    if(Math.abs(dy) >= 0.5){
      queueFrameScroll(dy);
    }
  }, { passive: true, capture: true });

  window.addEventListener("touchend", function(){
    lastTouchY = null;
  }, { passive: true, capture: true });
})();
</script>
<!-- SPARK_120HZ_SMOOTH_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", smooth_120hz + "\n</body>", 1)
else:
    html = html + smooth_120hz

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Optimize scroll and card rendering for smooth 120Hz frame pacing" && git push')
print("120HZ SMOOTH SCROLL PUSHED! v=", ver)
