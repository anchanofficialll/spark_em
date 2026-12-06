import base64, json, os, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

fix_block = r"""
<!-- SPARK_FORCE_LOGOUT_FIX_START -->
<script>
(function(){
  var SESSION_KEY = "spark_em_active_session_v1";

  function clearSessionKeys(){
    try{
      localStorage.removeItem(SESSION_KEY);
      localStorage.removeItem("spark_student_name");
      localStorage.removeItem("studentName");
      localStorage.removeItem("spark_student_username");
      localStorage.removeItem("spark_user_name");
    }catch(e){}
  }

  function showAuthScreenNow(){
    var modal = document.getElementById("spAuthModal");
    if(modal){
      if(typeof window.sparkSwitchAuthTab === "function"){
        var hasUsers = false;
        try{
          var u = JSON.parse(localStorage.getItem("spark_em_users_db_v1") || "{}");
          hasUsers = Object.keys(u).length > 0;
        }catch(e){}
        window.sparkSwitchAuthTab(hasUsers ? "login" : "signup");
      }
      var passEl = document.getElementById("spAuthPass");
      if(passEl) passEl.value = "";
      modal.style.setProperty("display", "flex", "important");
      modal.style.setProperty("z-index", "2147483647", "important");
      modal.classList.add("open");
    }
  }

  // Override window.sparkLogoutUser directly without relying on old regex match
  window.sparkLogoutUser = function(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
      try{ ev.stopImmediatePropagation(); }catch(e){}
    }
    clearSessionKeys();
    var pill = document.getElementById("spUserPill");
    if(pill) pill.remove();
    showAuthScreenNow();
  };

  function ensurePillClickable(){
    var pill = document.getElementById("spUserPill");
    if(pill){
      pill.style.pointerEvents = "auto";
      pill.style.zIndex = "2147483640";
      if(!pill.dataset.spForceLogoutBound){
        pill.dataset.spForceLogoutBound = "1";
        pill.addEventListener("click", window.sparkLogoutUser, true);
        pill.addEventListener("touchend", window.sparkLogoutUser, true);
      }
    }
  }

  function handleAnyLogoutTap(e){
    var t = e.target;
    if(!t) return;
    if(t.closest && t.closest("#spAuthModal")) return;
    var el = (t.closest && t.closest("button, a, [role='button'], div, span, li")) || t;
    var txt = ((el.innerText || el.textContent || "") + " " + (el.id || "")).trim().toLowerCase();
    if(el.id === "spUserPill" || /\b(logout|log\s*out|sign\s*out)\b/.test(txt)){
      window.sparkLogoutUser(e);
    }
  }

  document.addEventListener("click", handleAnyLogoutTap, true);
  document.addEventListener("touchend", handleAnyLogoutTap, true);

  ensurePillClickable();
  setInterval(ensurePillClickable, 800);
})();
</script>
<!-- SPARK_FORCE_LOGOUT_FIX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", fix_block + "\n</body>", 1)
else:
    html = html + fix_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Force-override sparkLogoutUser and bind touch/click events" && git push')
print("🔓 LOGOUT BUTTON FORCE FIXED & PUSHED! v=", ver)
