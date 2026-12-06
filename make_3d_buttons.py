import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_3D_BTNS_START -->.*?<!-- SPARK_3D_BTNS_END -->', '', html, flags=re.S)

patch_3d = r"""
<!-- SPARK_3D_BTNS_START -->
<style id="spark3dButtonsCss">
  button,
  [role="button"],
  .btn,
  .sp-btn,
  .sp-fab,
  .pa-btn,
  .ob-role,
  [class*="btn"] {
    position: relative;
    transform: translateY(0px);
    transition: transform 0.08s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.08s cubic-bezier(0.22, 1, 0.36, 1), filter 0.15s ease !important;
    box-shadow: 0 4px 0 rgba(15, 23, 42, 0.32), 0 8px 14px rgba(15, 23, 42, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.38) !important;
    will-change: transform, box-shadow;
  }

  button:active,
  [role="button"]:active,
  .btn:active,
  .sp-btn:active,
  .sp-fab:active,
  .pa-btn:active,
  .ob-role:active,
  [class*="btn"]:active,
  .sp-3d-pressed {
    transform: translateY(4px) !important;
    box-shadow: 0 1px 0 rgba(15, 23, 42, 0.25), 0 2px 6px rgba(15, 23, 42, 0.15), inset 0 2px 4px rgba(0, 0, 0, 0.18) !important;
    filter: brightness(0.97);
  }

  .sp-fab {
    box-shadow: 0 5px 0 rgba(15, 23, 42, 0.42), 0 10px 20px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
  }

  .sp-fab:active,
  .sp-fab.sp-3d-pressed {
    transform: translateY(4px) !important;
    box-shadow: 0 1px 0 rgba(15, 23, 42, 0.35), 0 4px 8px rgba(0, 0, 0, 0.2) !important;
  }
</style>
<script>
(function(){
  function bind3dPress(){
    var targets = document.querySelectorAll('button, [role="button"], .btn, .sp-btn, .sp-fab, .pa-btn, .ob-role, [class*="btn"]');
    targets.forEach(function(el){
      if(el.dataset.sp3dBound) return;
      el.dataset.sp3dBound = "1";
      el.addEventListener("pointerdown", function(){
        el.classList.add("sp-3d-pressed");
      }, {passive:true});
      var clearPress = function(){ el.classList.remove("sp-3d-pressed"); };
      el.addEventListener("pointerup", clearPress, {passive:true});
      el.addEventListener("pointercancel", clearPress, {passive:true});
      el.addEventListener("pointerleave", clearPress, {passive:true});
    });
  }
  bind3dPress();
  setInterval(bind3dPress, 700);
  new MutationObserver(bind3dPress).observe(document.documentElement, {childList:true, subtree:true});
})();
</script>
<!-- SPARK_3D_BTNS_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", patch_3d + "\n</body>", 1)
else:
    html = html + patch_3d

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Make all app buttons tactile 3D push style" && git push')
print("🧊 FULL 3D BUTTONS PUSHED! v=", ver)
