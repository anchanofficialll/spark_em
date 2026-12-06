import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_TOP_SOUND_PROFILE_START -->.*?<!-- SPARK_TOP_SOUND_PROFILE_END -->', '', html, flags=re.S)

top_hooks = r"""
<!-- SPARK_TOP_SOUND_PROFILE_START -->
<style id="sparkTopSoundProfileCss">
  /* Remove bottom floating SFX pill if present */
  #spGenZAudioBadge {
    display: none !important;
  }

  #spTopBarDock {
    position: fixed;
    top: 8px;
    right: 10px;
    z-index: 2147483638;
    display: flex;
    align-items: center;
    gap: 6px;
    pointer-events: auto;
  }

  .sp-top-hook-btn {
    border: 1px solid rgba(34, 211, 238, 0.45);
    background: rgba(15, 23, 42, 0.92);
    color: #f8fafc;
    border-radius: 999px;
    padding: 6px 11px;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.2px;
    cursor: pointer;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
    pointer-events: auto;
    touch-action: manipulation;
  }

  .sp-top-hook-btn.profile-hook {
    background: linear-gradient(90deg, rgba(34, 211, 238, 0.2), rgba(168, 85, 247, 0.2));
    border-color: rgba(34, 211, 238, 0.65);
    color: #e0f2fe;
  }
</style>

<script>
(function(){
  var SOUND_MUTED_KEY = "spark_em_soft_sound_muted_v1";

  function isSoundOn(){
    return localStorage.getItem(SOUND_MUTED_KEY) !== "1";
  }

  function setSoundState(on){
    localStorage.setItem(SOUND_MUTED_KEY, on ? "0" : "1");
    refreshTopHooks();
    if(on && typeof window.sparkPlaySoftSound === "function"){
      window.sparkPlaySoftSound("tap");
    }
  }

  function getStudentDisplay(){
    return (
      localStorage.getItem("spark_em_single_student_name_v1") ||
      localStorage.getItem("spark_student_name") ||
      localStorage.getItem("studentName") ||
      "Profile"
    ).trim();
  }

  function openProfileHook(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
    }
    if(typeof window.sparkPlaySoftSound === "function"){
      window.sparkPlaySoftSound("tap");
    }
    if(typeof window.sparkOpenMagDrawer === "function"){
      window.sparkOpenMagDrawer();
    } else if(typeof window.sparkOpenProfileDrawer === "function"){
      window.sparkOpenProfileDrawer();
    }
  }

  function toggleSoundHook(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
    }
    setSoundState(!isSoundOn());
  }

  function mountTopHooks(){
    if(!document.body) return;
    var dock = document.getElementById("spTopBarDock");
    if(!dock){
      dock = document.createElement("div");
      dock.id = "spTopBarDock";
      dock.innerHTML =
        '<button type="button" id="spTopSoundBtn" class="sp-top-hook-btn">🔊 Sound: On</button>' +
        '<button type="button" id="spTopProfileBtn" class="sp-top-hook-btn profile-hook">👤 Profile</button>';
      document.body.appendChild(dock);

      var sBtn = document.getElementById("spTopSoundBtn");
      var pBtn = document.getElementById("spTopProfileBtn");
      if(sBtn){
        sBtn.addEventListener("click", toggleSoundHook, true);
        sBtn.addEventListener("touchend", toggleSoundHook, true);
      }
      if(pBtn){
        pBtn.addEventListener("click", openProfileHook, true);
        pBtn.addEventListener("touchend", openProfileHook, true);
      }
    }
    refreshTopHooks();
  }

  function refreshTopHooks(){
    var sBtn = document.getElementById("spTopSoundBtn");
    var pBtn = document.getElementById("spTopProfileBtn");
    if(sBtn){
      sBtn.textContent = isSoundOn() ? "🔊 Sound: On" : "🔇 Sound: Off";
    }
    if(pBtn){
      var nm = getStudentDisplay();
      pBtn.textContent = "👤 " + (nm.length > 10 ? nm.slice(0, 10) + "…" : nm);
    }
  }

  // Hook existing "Sound" or "Profile" buttons anywhere in the app cleanly
  function hookExistingSoundAndProfileControls(){
    var els = document.querySelectorAll("button, a, [role='button'], div, span");
    els.forEach(function(el){
      if(!el || (el.closest && el.closest("#spTopBarDock"))) return;
      if(el.dataset.spTopHookBound) return;
      var txt = (el.innerText || el.textContent || "").trim().toLowerCase();
      if(!txt || txt.length > 28) return;

      if(txt === "sound" || txt === "sound on" || txt === "sound off" || txt === "toggle soft sound fx"){
        el.dataset.spTopHookBound = "1";
        el.addEventListener("click", toggleSoundHook, true);
      } else if(txt === "profile" || txt === "my profile" || txt === "open profile"){
        el.dataset.spTopHookBound = "1";
        el.addEventListener("click", openProfileHook, true);
      }
    });
  }

  mountTopHooks();
  hookExistingSoundAndProfileControls();
  setInterval(function(){
    mountTopHooks();
    hookExistingSoundAndProfileControls();
  }, 1200);
})();
</script>
<!-- SPARK_TOP_SOUND_PROFILE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", top_hooks + "\n</body>", 1)
else:
    html = html + top_hooks

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Place Sound and Profile hooks cleanly on top bar" && git push')
print("🔝 TOP SOUND & PROFILE HOOKS PUSHED! v=", ver)
