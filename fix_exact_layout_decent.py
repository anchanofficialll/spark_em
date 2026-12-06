import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Remove any "Gen-Z" text/labels so the UI stays clean and decent
html = html.replace("Electronic Mechanic • Gen-Z Pro", "Electronic Mechanic • ITI Practice")
html = html.replace("Gen-Z Student Profile Drawer", "Student Profile Drawer")
html = html.replace("Gen-Z", "SPARK")
html = html.replace("SPARK SFX", "Sound")
html = html.replace("Soft SFX", "Sound")

# Remove previous 3-in-1 and hide-old-controls blocks to replace cleanly
for pat in [
    r'<!-- SPARK_THREE_IN_ONE_START -->.*?<!-- SPARK_THREE_IN_ONE_END -->',
    r'<!-- SPARK_HIDE_OLD_CONTROLS_START -->.*?<!-- SPARK_HIDE_OLD_CONTROLS_END -->',
    r'<!-- SPARK_EXACT_LAYOUT_START -->.*?<!-- SPARK_EXACT_LAYOUT_END -->',
]:
    html = re.sub(pat, '', html, flags=re.S)

exact_block = r"""
<!-- SPARK_EXACT_LAYOUT_START -->
<style id="sparkExactLayoutCss">
  /* Hide standalone triple strip so Profile stays on top, Sound stays at bottom, and Light replaces old dark/light toggle */
  .sp-triple-group, #spTopBarDock {
    display: none !important;
  }

  /* Bottom Sound button (clean, decent, no SFX word) */
  #spBottomSoundBtn {
    position: fixed !important;
    bottom: 14px !important;
    right: 14px !important;
    top: auto !important;
    left: auto !important;
    z-index: 2147483635 !important;
    background: #0f172a !important;
    color: #f8fafc !important;
    border: 1px solid rgba(148, 163, 184, 0.35) !important;
    border-radius: 10px !important;
    padding: 7px 12px !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    cursor: pointer !important;
    pointer-events: auto !important;
    touch-action: manipulation !important;
  }

  /* Replacement Light toggle button styled cleanly in place of old Dark/Light button */
  .sp-new-light-btn {
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: #1e293b;
    color: #f8fafc;
    border-radius: 10px;
    padding: 6px 11px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    pointer-events: auto;
    touch-action: manipulation;
  }

  body.sp-light-mode {
    background: #f8fafc !important;
    color: #0f172a !important;
  }
  body.sp-light-mode #spBottomSoundBtn {
    background: #ffffff !important;
    color: #0f172a !important;
    border-color: rgba(15, 23, 42, 0.25) !important;
  }
  body.sp-light-mode .sp-new-light-btn {
    background: #ffffff;
    color: #0f172a;
    border-color: rgba(15, 23, 42, 0.25);
  }
</style>

<script>
(function(){
  var SOUND_MUTED_KEY = "spark_em_soft_sound_muted_v1";
  var LIGHT_MODE_KEY = "spark_em_light_mode_v1";

  function isSoundOn(){
    return localStorage.getItem(SOUND_MUTED_KEY) !== "1";
  }

  function isLightOn(){
    return localStorage.getItem(LIGHT_MODE_KEY) === "1";
  }

  function playDecentClick(){
    if(!isSoundOn()) return;
    if(typeof window.n9PlaySound === "function"){
      window.n9PlaySound("tap");
    }
  }

  function setLightState(on){
    try{ localStorage.setItem(LIGHT_MODE_KEY, on ? "1" : "0"); }catch(e){}
    if(document.body){
      document.body.classList.toggle("sp-light-mode", !!on);
    }
    // Also sync any existing dark-mode class names if the underlying app uses them
    if(document.documentElement){
      document.documentElement.classList.toggle("light-mode", !!on);
      document.documentElement.classList.toggle("light", !!on);
    }
    syncLabels();
  }

  function toggleLight(ev){
    if(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e){} }
    setLightState(!isLightOn());
    playDecentClick();
  }

  function toggleSound(ev){
    if(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e){} }
    var nextOn = !isSoundOn();
    try{ localStorage.setItem(SOUND_MUTED_KEY, nextOn ? "0" : "1"); }catch(e){}
    if(nextOn) playDecentClick();
    syncLabels();
  }

  function openTopProfile(ev){
    if(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e){} }
    playDecentClick();
    if(typeof window.n9OpenDrawer === "function"){
      window.n9OpenDrawer();
    } else if(typeof window.sparkOpenMagDrawer === "function"){
      window.sparkOpenMagDrawer();
    }
  }

  // 1. Replace old Dark/Light button with our new Light toggle button
  function replaceOldLightControl(){
    if(document.querySelector(".sp-new-light-btn")) return;

    var all = document.querySelectorAll("button, a, [role='button'], div, span");
    for(var i = 0; i < all.length; i++){
      var el = all[i];
      if(!el || (el.closest && (el.closest("#n9ProfileDrawer") || el.closest("#n9TeacherModal") || el.closest("#n9NameModal")))) continue;
      var txt = (el.innerText || el.textContent || "").trim().toLowerCase();
      var idcls = ((el.id || "") + " " + (el.className || "")).toLowerCase();
      if(
        txt === "dark" || txt === "light" || txt === "dark mode" || txt === "light mode" ||
        txt === "theme" || txt === "light: on" || txt === "light: off" ||
        /\b(theme-toggle|dark-toggle|light-toggle|theme_btn)\b/.test(idcls)
      ){
        var newBtn = document.createElement("button");
        newBtn.type = "button";
        newBtn.className = "sp-new-light-btn";
        newBtn.addEventListener("click", toggleLight, true);
        el.parentNode.replaceChild(newBtn, el);
        return;
      }
    }

    // Fallback: mount inside top actions if no old theme button existed
    var topActions = document.querySelector(".n9-top-actions");
    if(topActions){
      var fbBtn = document.createElement("button");
      fbBtn.type = "button";
      fbBtn.className = "sp-new-light-btn";
      fbBtn.addEventListener("click", toggleLight, true);
      topActions.appendChild(fbBtn);
    }
  }

  // 2. Keep Profile only on top; hide any bottom/extra duplicate Profile buttons
  function enforceTopProfileOnly(){
    var topBtn = document.getElementById("n9ProfileBtn");
    if(topBtn){
      topBtn.style.setProperty("display", "inline-flex", "important");
      topBtn.addEventListener("click", openTopProfile, true);
    }

    document.querySelectorAll("button, a, [role='button']").forEach(function(el){
      if(!el || el.id === "n9ProfileBtn") return;
      if(el.closest && (el.closest("#n9ProfileDrawer") || el.closest("#n9TeacherModal") || el.closest("#n9NameModal"))) return;
      var txt = (el.innerText || el.textContent || "").trim().toLowerCase();
      if(txt === "profile" || txt === "my profile"){
        var rect = el.getBoundingClientRect();
        // Hide bottom or duplicate profile buttons so Profile stays cleanly on top
        if(rect.top > window.innerHeight * 0.45){
          el.style.setProperty("display", "none", "important");
        }
      }
    });
  }

  // 3. Remove top sound button; keep Sound at bottom cleanly
  function enforceBottomSoundOnly(){
    var topSnd = document.getElementById("n9SoundBtn");
    if(topSnd) topSnd.style.setProperty("display", "none", "important");

    var oldBadge = document.getElementById("spGenZAudioBadge");
    if(oldBadge) oldBadge.style.setProperty("display", "none", "important");

    if(!document.body) return;
    var bBtn = document.getElementById("spBottomSoundBtn");
    if(!bBtn){
      bBtn = document.createElement("button");
      bBtn.id = "spBottomSoundBtn";
      bBtn.type = "button";
      bBtn.addEventListener("click", toggleSound, true);
      document.body.appendChild(bBtn);
    }
  }

  function syncLabels(){
    var sOn = isSoundOn();
    var lOn = isLightOn();
    var bBtn = document.getElementById("spBottomSoundBtn");
    if(bBtn){
      bBtn.textContent = sOn ? "Sound: On" : "Sound: Off";
    }
    document.querySelectorAll(".sp-new-light-btn").forEach(function(btn){
      btn.textContent = lOn ? "Light: On" : "Light: Off";
    });
  }

  function runAll(){
    replaceOldLightControl();
    enforceTopProfileOnly();
    enforceBottomSoundOnly();
    syncLabels();
  }

  setLightState(isLightOn());
  runAll();
  setInterval(runAll, 1000);
})();
</script>
<!-- SPARK_EXACT_LAYOUT_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", exact_block + "\n</body>", 1)
else:
    html = html + exact_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Keep Profile on top, Sound at bottom, replace old light toggle, and remove Gen-Z labels" && git push')
print("DONE! EXACT LAYOUT & DECENT LABELS PUSHED! v=", ver)
