import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_FLY_HEADER_START -->.*?<!-- SPARK_FLY_HEADER_END -->', '', html, flags=re.S)

fly_block = r"""
<!-- SPARK_FLY_HEADER_START -->
<style id="sparkFlyHeaderCss">
  #sparkFlyBackdrop {
    position: fixed;
    inset: 0;
    z-index: 99995;
    background: #020617;
    pointer-events: none;
    opacity: 1;
    transition: opacity 0.35s ease;
  }
  #sparkFlyBackdrop.fade-out {
    opacity: 0;
  }
  #sparkFlyMover {
    position: fixed;
    left: 50%;
    top: 48%;
    transform: translate3d(-50%, -50%, 0) scale(1);
    transform-origin: top left;
    z-index: 99996;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px;
    border-radius: 12px;
    background: rgba(15, 23, 42, 0.92);
    color: #ffffff;
    font-weight: 800;
    font-size: 16px;
    letter-spacing: 0.4px;
    pointer-events: none;
    will-change: transform, opacity;
    transition: transform 0.78s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.32s ease 0.52s, background 0.3s ease;
  }
  #sparkFlyMover .spark-fly-bolt {
    width: 24px;
    height: 24px;
    border-radius: 7px;
    background: #10b981;
    color: #facc15;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    font-weight: 900;
    flex-shrink: 0;
  }
</style>

<script>
(function(){
  if(window.__sparkFlyHeaderRan) return;
  window.__sparkFlyHeaderRan = true;

  function findTopSparkTarget(){
    var candidates = document.querySelectorAll("header *, nav *, div, span, a, h1, h2");
    for(var i = 0; i < candidates.length; i++){
      var el = candidates[i];
      if(!el || !el.getBoundingClientRect) continue;
      if(el.id && el.id.indexOf("sparkFly") === 0) continue;
      var txt = (el.textContent || "").trim();
      if(txt === "SPARK EM"){
        var r = el.getBoundingClientRect();
        if(r.width > 20 && r.height > 10 && r.top >= 0 && r.top < 140 && r.left < 260){
          return r;
        }
      }
    }
    return { left: 14, top: 34, width: 96, height: 24 };
  }

  function runFlyAnimation(){
    if(!document.body) return;

    var bg = document.createElement("div");
    bg.id = "sparkFlyBackdrop";

    var mover = document.createElement("div");
    mover.id = "sparkFlyMover";
    mover.innerHTML = '<span class="spark-fly-bolt">⚡</span><span>SPARK EM</span>';

    document.body.appendChild(bg);
    document.body.appendChild(mover);

    // Pause briefly so user sees the intro badge, then fly up to top SPARK EM spot
    setTimeout(function(){
      var targetRect = findTopSparkTarget();
      var moverRect = mover.getBoundingClientRect();

      var deltaX = targetRect.left - moverRect.left;
      var deltaY = targetRect.top - moverRect.top;
      var scaleRatio = Math.max(0.65, Math.min(1, (targetRect.height || 24) / Math.max(24, moverRect.height || 36)));

      mover.style.background = "transparent";
      mover.style.transform = "translate3d(" + deltaX + "px, " + deltaY + "px, 0) scale(" + scaleRatio + ")";
      bg.classList.add("fade-out");
    }, 850);

    setTimeout(function(){
      if(mover && mover.parentNode) mover.parentNode.removeChild(mover);
      if(bg && bg.parentNode) bg.parentNode.removeChild(bg);
    }, 1800);
  }

  if(document.readyState === "loading"){
    document.addEventListener("DOMContentLoaded", function(){
      setTimeout(runFlyAnimation, 120);
    });
  } else {
    setTimeout(runFlyAnimation, 120);
  }
})();
</script>
<!-- SPARK_FLY_HEADER_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", fly_block + "\n</body>", 1)
else:
    html = html + fly_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Animate SPARK EM badge flying smoothly up to top header position" && git push')
print("SPARK EM FLY-TO-HEADER ANIMATION PUSHED! v=", ver)
