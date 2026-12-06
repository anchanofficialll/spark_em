import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove sticky/floating top bars or floating sound badges if present
html = re.sub(r'<!-- SPARK_TOP_SOUND_PROFILE_START -->.*?<!-- SPARK_TOP_SOUND_PROFILE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_THREE_IN_ONE_START -->.*?<!-- SPARK_THREE_IN_ONE_END -->', '', html, flags=re.S)

three_in_one = r"""
<!-- SPARK_THREE_IN_ONE_START -->
<style id="sparkThreeInOneCss">
  /* Hide separate floating pills so all 3 stay together cleanly in one decent group */
  #spGenZAudioBadge, #spTopBarDock, #n9TopBar {
    display: none !important;
  }

  .sp-triple-group {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 6px;
    border-radius: 12px;
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.24);
    vertical-align: middle;
  }

  .sp-triple-btn {
    border: 1px solid rgba(148, 163, 184, 0.28);
    background: rgba(30, 41, 59, 0.85);
    color: #f1f5f9;
    border-radius: 9px;
    padding: 5px 9px;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    line-height: 1.2;
    pointer-events: auto;
    touch-action: manipulation;
  }

  .sp-triple-btn.active-mode {
    border-color: rgba(56, 189, 248, 0.65);
    color: #7dd3fc;
  }

  body.sp-light-theme {
    background: #f8fafc !important;
    color: #0f172a !important;
  }
  body.sp-light-theme .sp-triple-group {
    background: rgba(241, 245, 249, 0.92);
    border-color: rgba(15, 23, 42, 0.16);
  }
  body.sp-light-theme .sp-triple-btn {
    background: #ffffff;
    color: #0f172a;
    border-color: rgba(15, 23, 42, 0.2);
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

  function applyLightMode(on){
    try{ localStorage.setItem(LIGHT_KEY, on ? "1" : "0"); }catch(e){}
    if(document.body){
      document.body.classList.toggle("sp-light-theme", !!on);
    }
    syncTripleButtons();
  }

  function toggleSound(ev){
    if(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e){} }
    var nextOn = !isSoundOn();
    try{ localStorage.setItem(SOUND_KEY, nextOn ? "0" : "1"); }catch(e){}
    if(nextOn && typeof window.n9PlaySound === "function"){
      window.n9PlaySound("tap");
    }
    syncTripleButtons();
  }

  function toggleLight(ev){
    if(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e){} }
    applyLightMode(!isLightOn());
    if(isSoundOn() && typeof window.n9PlaySound === "function"){
      window.n9PlaySound("tap");
    }
  }

  function openProfile(ev){
    if(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e){} }
    if(isSoundOn() && typeof window.n9PlaySound === "function"){
      window.n9PlaySound("tap");
    }
    if(typeof window.n9OpenDrawer === "function"){
      window.n9OpenDrawer();
    } else if(typeof window.sparkOpenMagDrawer === "function"){
      window.sparkOpenMagDrawer();
    }
  }

  function createTripleBar(){
    var wrap = document.createElement("div");
    wrap.className = "sp-triple-group";
    wrap.setAttribute("data-sp-triple", "1");

    var pBtn = document.createElement("button");
    pBtn.type = "button";
    pBtn.className = "sp-triple-btn sp-btn-profile active-mode";
    pBtn.textContent = "Profile";
    pBtn.addEventListener("click", openProfile, true);

    var sBtn = document.createElement("button");
    sBtn.type = "button";
    sBtn.className = "sp-triple-btn sp-btn-sound";
    sBtn.textContent = "Sound";
    sBtn.addEventListener("click", toggleSound, true);

    var lBtn = document.createElement("button");
    lBtn.type = "button";
    lBtn.className = "sp-triple-btn sp-btn-light";
    lBtn.textContent = "Light";
    lBtn.addEventListener("click", toggleLight, true);

    wrap.appendChild(pBtn);
    wrap.appendChild(sBtn);
    wrap.appendChild(lBtn);
    return wrap;
  }

  function mountTripleInHeader(){
    if(!document.body) return;
    if(document.querySelector(".sp-triple-group")){
      syncTripleButtons();
      return;
    }
    // Place cleanly inside existing top header/nav bar if present, else inside first container
    var target =
      document.querySelector("header, nav, .header, .top-bar, .topbar, .navbar") ||
      document.body.firstElementChild ||
      document.body;

    if(target){
      target.appendChild(createTripleBar());
    }
    syncTripleButtons();
  }

  function syncTripleButtons(){
    var sOn = isSoundOn();
    var lOn = isLightOn();
    document.querySelectorAll(".sp-btn-sound").forEach(function(b){
      b.textContent = sOn ? "Sound: On" : "Sound: Off";
    });
    document.querySelectorAll(".sp-btn-light").forEach(function(b){
      b.textContent = lOn ? "Light: On" : "Light: Off";
    });
  }

  applyLightMode(isLightOn());
  mountTripleInHeader();
  setInterval(mountTripleInHeader, 1200);
})();
</script>
<!-- SPARK_THREE_IN_ONE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", three_in_one + "\n</body>", 1)
else:
    html = html + three_in_one

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Group Profile, Sound, and Light controls cleanly in one decent bar" && git push')
print("🎛️ PROFILE + SOUND + LIGHT GROUPED CLEANLY! v=", ver)
