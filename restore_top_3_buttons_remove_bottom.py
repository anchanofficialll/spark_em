import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Clean previous exact_layout block that moved Sound to bottom
html = re.sub(r'<!-- SPARK_EXACT_LAYOUT_START -->.*?<!-- SPARK_EXACT_LAYOUT_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_RESTORE_TOP_3_START -->.*?<!-- SPARK_RESTORE_TOP_3_END -->', '', html, flags=re.S)

restore_block = r"""
<!-- SPARK_RESTORE_TOP_3_START -->
<style id="sparkRestoreTop3Css">
  /* Strictly remove bottom sound/status buttons so nothing extra appears at bottom */
  #spBottomSoundBtn, #spGenZAudioBadge, #spUserPill {
    display: none !important;
  }

  /* Keep the 3-button group cleanly together on top */
  .sp-triple-group, #spTopBarDock {
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    visibility: visible !important;
  }

  .sp-triple-btn {
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: rgba(15, 23, 42, 0.9);
    color: #f8fafc;
    border-radius: 9px;
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    pointer-events: auto;
    touch-action: manipulation;
  }

  body.sp-light-theme {
    background: #f8fafc !important;
    color: #0f172a !important;
  }
  body.sp-light-theme .sp-triple-btn {
    background: #ffffff;
    color: #0f172a;
    border-color: rgba(15, 23, 42, 0.25);
  }
</style>

<script>
(function(){
  var SOUND_KEY = "spark_em_soft_sound_muted_v1";
  var LIGHT_KEY = "spark_em_light_mode_v1";

  function isSoundOn(){
    return localStorage.getItem(SOUND_KEY) !== "1";
  }
  function isLightOn(){
    return localStorage.getItem(LIGHT_KEY) === "1";
  }

  function applyLight(on){
    try{ localStorage.setItem(LIGHT_KEY, on ? "1" : "0"); }catch(e){}
    if(document.body){
      document.body.classList.toggle("sp-light-theme", !!on);
    }
    sync3Buttons();
  }

  function onProfileTap(e){
    if(e){ try{ e.preventDefault(); e.stopPropagation(); }catch(err){} }
    if(isSoundOn() && typeof window.n9PlaySound === "function") window.n9PlaySound("tap");
    if(typeof window.n9OpenDrawer === "function"){
      window.n9OpenDrawer();
    } else if(typeof window.sparkOpenMagDrawer === "function"){
      window.sparkOpenMagDrawer();
    }
  }

  function onSoundTap(e){
    if(e){ try{ e.preventDefault(); e.stopPropagation(); }catch(err){} }
    var nextOn = !isSoundOn();
    try{ localStorage.setItem(SOUND_KEY, nextOn ? "0" : "1"); }catch(e){}
    if(nextOn && typeof window.n9PlaySound === "function") window.n9PlaySound("tap");
    sync3Buttons();
  }

  function onLightTap(e){
    if(e){ try{ e.preventDefault(); e.stopPropagation(); }catch(err){} }
    applyLight(!isLightOn());
    if(isSoundOn() && typeof window.n9PlaySound === "function") window.n9PlaySound("tap");
  }

  function ensureTop3Group(){
    if(!document.body) return;
    // Remove any bottom sound button if present
    ["spBottomSoundBtn", "spGenZAudioBadge", "spUserPill"].forEach(function(id){
      var el = document.getElementById(id);
      if(el && el.parentNode) el.parentNode.removeChild(el);
    });

    var group = document.querySelector(".sp-triple-group");
    if(!group){
      group = document.createElement("div");
      group.className = "sp-triple-group";

      var b1 = document.createElement("button");
      b1.type = "button";
      b1.className = "sp-triple-btn sp-b-profile";
      b1.textContent = "Profile";
      b1.addEventListener("click", onProfileTap, true);

      var b2 = document.createElement("button");
      b2.type = "button";
      b2.className = "sp-triple-btn sp-b-sound";
      b2.textContent = "Sound";
      b2.addEventListener("click", onSoundTap, true);

      var b3 = document.createElement("button");
      b3.type = "button";
      b3.className = "sp-triple-btn sp-b-light";
      b3.textContent = "Light";
      b3.addEventListener("click", onLightTap, true);

      group.appendChild(b1);
      group.appendChild(b2);
      group.appendChild(b3);
    }

    // Place group in top bar / header area
    var topTarget =
      document.querySelector(".n9-top-actions") ||
      document.querySelector("header, nav, .header, .top-bar, .topbar, .navbar") ||
      document.body.firstElementChild;

    if(topTarget && group.parentElement !== topTarget){
      topTarget.appendChild(group);
    }
    sync3Buttons();
  }

  function sync3Buttons(){
    var sOn = isSoundOn();
    var lOn = isLightOn();
    document.querySelectorAll(".sp-b-sound").forEach(function(b){
      b.textContent = sOn ? "Sound: On" : "Sound: Off";
    });
    document.querySelectorAll(".sp-b-light").forEach(function(b){
      b.textContent = lOn ? "Light: On" : "Light: Off";
    });
  }

  applyLight(isLightOn());
  ensureTop3Group();
  setInterval(ensureTop3Group, 1000);
})();
</script>
<!-- SPARK_RESTORE_TOP_3_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", restore_block + "\n</body>", 1)
else:
    html = html + restore_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Restore 3 buttons on top and remove bottom sound button" && git push')
print("TOP 3 BUTTONS RESTORED & BOTTOM REMOVED! v=", ver)
