import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_LB_AUTOSYNC_START -->.*?<!-- SPARK_LB_AUTOSYNC_END -->', '', html, flags=re.S)

sync_hook = r"""
<!-- SPARK_LB_AUTOSYNC_START -->
<script>
(function(){
  var BIN_ID = "6b141adf75de94618d454e0f";
  var API_KEY = "$2a$10$.YORhmpDTR7k2kaixht5rOut445cVc.zVO/Tid3IrxiJjMV/AYEtS";
  var LAST_SENT_KEY = "spark_em_last_lb_sent_v1";

  function getActiveStudent(){
    try{
      var s = JSON.parse(localStorage.getItem("spark_em_active_session_v1") || "null");
      if(s && (s.name || s.username)) return s.name || s.username;
    }catch(e){}
    return localStorage.getItem("spark_student_name") || localStorage.getItem("studentName") || localStorage.getItem("spark_em_unique_student_key_v1") || "Student";
  }

  function extractScoreFromText(txt){
    if(!txt) return null;
    // Matches patterns like "Score: 18", "18 / 20", "18/20", "120 pts", "85%"
    var m1 = txt.match(/(?:score|marks?|points?|pts)\s*[:\-]?\s*(\d{1,4})/i);
    if(m1 && m1[1]) return Number(m1[1]);
    var m2 = txt.match(/\b(\d{1,3})\s*\/\s*(\d{1,3})\b/);
    if(m2 && m2[1]) return Number(m2[1]);
    return null;
  }

  window.sparkForceSyncNow = async function(customScore){
    var sc = (typeof customScore === "number" && !isNaN(customScore)) ? customScore : null;
    if(sc === null){
      var bodyTxt = (document.body && document.body.innerText) || "";
      sc = extractScoreFromText(bodyTxt);
    }
    if(sc === null){
      var inp = prompt("Enter score to sync to global leaderboard:");
      if(inp === null || inp.trim() === "") return;
      sc = Number(inp.trim());
    }
    if(isNaN(sc)) return;

    var name = getActiveStudent();
    if(typeof window.sparkSubmitLeaderboardScore === "function"){
      await window.sparkSubmitLeaderboardScore(sc, name);
      if(typeof window.sparkRefreshLeaderboard === "function"){
        await window.sparkRefreshLeaderboard();
      }
      alert("Leaderboard synced! Name: " + name + " | Score: " + sc);
    }
  };

  // Auto-watch screen text for score/result changes after quiz completion
  var lastSig = "";
  setInterval(function(){
    var txt = (document.body && document.body.innerText) || "";
    if(!txt) return;
    var sc = extractScoreFromText(txt);
    if(sc === null) return;
    var name = getActiveStudent();
    var sig = name + "::" + sc;
    if(sig !== lastSig && localStorage.getItem(LAST_SENT_KEY) !== sig){
      lastSig = sig;
      localStorage.setItem(LAST_SENT_KEY, sig);
      if(typeof window.sparkSubmitLeaderboardScore === "function"){
        window.sparkSubmitLeaderboardScore(sc, name);
      }
    }
  }, 2000);

  // Add a clean Sync button inside any leaderboard container if not already present
  setInterval(function(){
    var targets = document.querySelectorAll('[id*="leaderboard" i], [class*="leaderboard" i]');
    targets.forEach(function(el){
      if(el.tagName === "BUTTON" || el.tagName === "A") return;
      if(el.querySelector("[data-sp-sync-btn]")) return;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.setAttribute("data-sp-sync-btn", "1");
      btn.textContent = "🔄 Sync Score";
      btn.style.cssText = "margin:6px 0;padding:6px 10px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:800;font-size:11px;cursor:pointer;";
      btn.onclick = function(ev){
        ev.preventDefault();
        ev.stopPropagation();
        window.sparkForceSyncNow();
      };
      el.insertBefore(btn, el.firstChild);
    });
  }, 1500);
})();
</script>
<!-- SPARK_LB_AUTOSYNC_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", sync_hook + "\n</body>", 1)
else:
    html = html + sync_hook

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Auto-hook quiz score and add Sync button to leaderboard" && git push')
print("🔄 LEADERBOARD AUTO-SYNC HOOK PUSHED! v=", ver)
