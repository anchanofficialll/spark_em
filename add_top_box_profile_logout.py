import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_TOP_BOX_PROFILE_START -->.*?<!-- SPARK_TOP_BOX_PROFILE_END -->', '', html, flags=re.S)

top_profile_block = r"""
<!-- SPARK_TOP_BOX_PROFILE_START -->
<style id="sparkTopBoxProfileCss">
  #sparkTopProfileBar {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    border-radius: 11px;
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.35);
    color: #f8fafc;
    font-size: 12px;
    font-weight: 700;
    margin-top: 6px;
  }
  #sparkTopProfileLogoutBtn {
    padding: 4px 9px;
    border-radius: 8px;
    border: 1px solid rgba(248, 113, 113, 0.45);
    background: rgba(220, 38, 38, 0.2);
    color: #fecaca;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
  }
  #sparkTopProfileLogoutBtn:hover {
    background: #dc2626;
    color: #ffffff;
  }
</style>

<script>
(function(){
  var ACTIVE_ACC_KEY = "spark_em_active_student_acc_v1";

  function getActiveAccount(){
    try {
      var raw = localStorage.getItem(ACTIVE_ACC_KEY);
      if(!raw) return null;
      var parsed = JSON.parse(raw);
      if(parsed && parsed.username && String(parsed.username).trim()){
        return { username: String(parsed.username).trim() };
      }
    } catch(e){}
    return null;
  }

  function clearActiveAccount(){
    try {
      localStorage.removeItem(ACTIVE_ACC_KEY);
    } catch(e){}
    // Also refresh shop auth view if open
    var logoutShopBtn = document.querySelector("#sparkStudentPinBox button");
    if(logoutShopBtn && logoutShopBtn.textContent === "Logout"){
      logoutShopBtn.click();
    }
  }

  function findTopBoxContainer(){
    var lbBtn = document.getElementById("sparkFastAttBtn");
    if(lbBtn && lbBtn.parentNode && lbBtn.parentNode.parentNode){
      return lbBtn.parentNode.parentNode;
    }
    var allBtns = Array.prototype.slice.call(document.querySelectorAll("button, a, div"));
    for(var i = 0; i < allBtns.length; i++){
      var t = (allBtns[i].innerText || "").toLowerCase();
      if(t.indexOf("leaderboard") !== -1 && t.indexOf("check online updates") !== -1){
        return allBtns[i];
      }
    }
    return null;
  }

  function syncTopBoxProfile(){
    var acc = getActiveAccount();
    var bar = document.getElementById("sparkTopProfileBar");

    if(!acc){
      if(bar && bar.parentNode){
        bar.parentNode.removeChild(bar);
      }
      return;
    }

    var container = findTopBoxContainer();
    if(!container) return;

    if(!bar){
      bar = document.createElement("div");
      bar.id = "sparkTopProfileBar";

      var nameSpan = document.createElement("span");
      nameSpan.id = "sparkTopProfileName";

      var outBtn = document.createElement("button");
      outBtn.id = "sparkTopProfileLogoutBtn";
      outBtn.type = "button";
      outBtn.textContent = "Logout";
      outBtn.onclick = function(e){
        if(e && e.preventDefault) e.preventDefault();
        if(e && e.stopPropagation) e.stopPropagation();
        clearActiveAccount();
        syncTopBoxProfile();
      };

      bar.appendChild(nameSpan);
      bar.appendChild(outBtn);
      container.appendChild(bar);
    } else if(bar.parentNode !== container){
      container.appendChild(bar);
    }

    var nameEl = document.getElementById("sparkTopProfileName");
    if(nameEl){
      nameEl.textContent = "Profile: " + acc.username;
    }
  }

  syncTopBoxProfile();
  setInterval(syncTopBoxProfile, 500);
})();
</script>
<!-- SPARK_TOP_BOX_PROFILE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", top_profile_block + "\n</body>", 1)
else:
    html = html + top_profile_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Show created profile username and logout button inside top box" && git push')
print("TOP BOX PROFILE & LOGOUT PUSHED! v=", ver)
