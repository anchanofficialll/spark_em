import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_3D_BTNS_START -->.*?<!-- SPARK_3D_BTNS_END -->', '', html, flags=re.S)

full_3d = r"""
<!-- SPARK_3D_BTNS_START -->
<style id="sparkFull3dCss">
  .sp-3d-btn {
    position: relative !important;
    overflow: hidden !important;
    border-bottom: 5px solid rgba(0, 0, 0, 0.36) !important;
    border-top: 1px solid rgba(255, 255, 255, 0.45) !important;
    border-left: 1px solid rgba(255, 255, 255, 0.22) !important;
    border-right: 1px solid rgba(0, 0, 0, 0.18) !important;
    background-image: linear-gradient(
      180deg,
      rgba(255, 255, 255, 0.28) 0%,
      rgba(255, 255, 255, 0.06) 45%,
      rgba(0, 0, 0, 0.14) 100%
    ) !important;
    box-shadow:
      0 7px 0 rgba(15, 23, 42, 0.34),
      0 13px 22px rgba(0, 0, 0, 0.28),
      inset 0 1px 0 rgba(255, 255, 255, 0.45) !important;
    transform: translateY(0px) perspective(600px) rotateX(2deg) !important;
    transition:
      transform 0.07s cubic-bezier(0.22, 1, 0.36, 1),
      box-shadow 0.07s cubic-bezier(0.22, 1, 0.36, 1),
      border-bottom-width 0.07s cubic-bezier(0.22, 1, 0.36, 1) !important;
    will-change: transform, box-shadow, border-bottom-width;
  }

  .sp-3d-btn::after {
    content: "" !important;
    position: absolute !important;
    top: 0 !important;
    left: -120% !important;
    width: 65% !important;
    height: 100% !important;
    background: linear-gradient(
      115deg,
      transparent 20%,
      rgba(255, 255, 255, 0.24) 50%,
      transparent 80%
    ) !important;
    transform: skewX(-20deg) !important;
    pointer-events: none !important;
  }

  .sp-3d-btn.sp-3d-down {
    transform: translateY(5px) perspective(600px) rotateX(0deg) scale(0.985) !important;
    border-bottom-width: 1px !important;
    box-shadow:
      0 1px 0 rgba(15, 23, 42, 0.3),
      0 3px 8px rgba(0, 0, 0, 0.2),
      inset 0 3px 6px rgba(0, 0, 0, 0.25) !important;
  }

  .sp-fab.sp-3d-btn {
    border-bottom: 5px solid rgba(0, 0, 0, 0.45) !important;
    box-shadow:
      0 8px 0 rgba(15, 23, 42, 0.45),
      0 14px 24px rgba(0, 0, 0, 0.35),
      inset 0 1px 0 rgba(255, 255, 255, 0.5) !important;
  }

  .sp-fab.sp-3d-btn.sp-3d-down {
    transform: translateY(5px) scale(0.97) !important;
    border-bottom-width: 1px !important;
    box-shadow:
      0 2px 0 rgba(15, 23, 42, 0.35),
      0 5px 10px rgba(0, 0, 0, 0.22),
      inset 0 3px 6px rgba(0, 0, 0, 0.28) !important;
  }
</style>
<script>
(function(){
  function upgradeFull3d(){
    var sel = 'button, [role="button"], .btn, .sp-btn, .sp-fab, .pa-btn, .ob-role, [class*="btn"]';
    document.querySelectorAll(sel).forEach(function(el){
      el.classList.add("sp-3d-btn");
      if(el.dataset.spFull3d) return;
      el.dataset.spFull3d = "1";
      el.addEventListener("pointerdown", function(){
        el.classList.add("sp-3d-down");
      }, {passive:true});
      var up = function(){ el.classList.remove("sp-3d-down"); };
      el.addEventListener("pointerup", up, {passive:true});
      el.addEventListener("pointercancel", up, {passive:true});
      el.addEventListener("pointerleave", up, {passive:true});
    });
  }
  upgradeFull3d();
  setInterval(upgradeFull3d, 600);
  new MutationObserver(upgradeFull3d).observe(document.documentElement, {childList:true, subtree:true});
})();
</script>
<!-- SPARK_3D_BTNS_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", full_3d + "\n</body>", 1)
else:
    html = html + full_3d

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Full thick 3D depth and gloss buttons" && git push')
print("🧊 FULL 3D BUTTONS PUSHED! v=", ver)
