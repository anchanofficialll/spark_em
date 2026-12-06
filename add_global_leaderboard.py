import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_GLOBAL_LB_START -->.*?<!-- SPARK_GLOBAL_LB_END -->', '', html, flags=re.S)

lb_code = r"""
<!-- SPARK_GLOBAL_LB_START -->
<script>
(function(){
  // Configure your JSONBin details if using shared cloud leaderboard:
  var JSONBIN_BIN_ID = "";   // e.g. "65f123abc456..."
  var JSONBIN_API_KEY = "";  // e.g. "$2a$10$..."
  var LOCAL_LB_KEY = "spark_em_shared_lb_cache_v1";
  var UID_KEY = "spark_em_unique_student_key_v1";

  function getStudentId(){
    try{
      return localStorage.getItem(UID_KEY) || ("STU-" + Math.random().toString(36).slice(2,6).toUpperCase());
    }catch(e){
      return "STU-USER";
    }
  }

  function loadLocalScores(){
    try{
      var raw = localStorage.getItem(LOCAL_LB_KEY);
      var arr = raw ? JSON.parse(raw) : [];
      return Array.isArray(arr) ? arr : [];
    }catch(e){
      return [];
    }
  }

  function saveLocalScores(arr){
    try{ localStorage.setItem(LOCAL_LB_KEY, JSON.stringify(arr)); }catch(e){}
  }

  function sortScores(list){
    return list.slice().sort(function(a, b){
      return (Number(b.score) || 0) - (Number(a.score) || 0);
    });
  }

  async function fetchCloudScores(){
    var localList = loadLocalScores();
    if(!JSONBIN_BIN_ID || !JSONBIN_API_KEY){
      return sortScores(localList);
    }
    try{
      var res = await fetch("https://api.jsonbin.io/v3/b/" + JSONBIN_BIN_ID + "/latest", {
        headers: { "X-Master-Key": JSONBIN_API_KEY }
      });
      if(!res.ok) return sortScores(localList);
      var data = await res.json();
      var rec = (data && data.record && Array.isArray(data.record.scores)) ? data.record.scores : [];
      var mergedMap = {};
      localList.concat(rec).forEach(function(item){
        if(!item || !item.id) return;
        var prev = mergedMap[item.id];
        if(!prev || (Number(item.score) || 0) >= (Number(prev.score) || 0)){
          mergedMap[item.id] = item;
        }
      });
      var merged = sortScores(Object.values(mergedMap));
      saveLocalScores(merged);
      return merged;
    }catch(e){
      return sortScores(localList);
    }
  }

  async function pushCloudScores(mergedList){
    saveLocalScores(mergedList);
    if(!JSONBIN_BIN_ID || !JSONBIN_API_KEY) return;
    try{
      await fetch("https://api.jsonbin.io/v3/b/" + JSONBIN_BIN_ID, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "X-Master-Key": JSONBIN_API_KEY
        },
        body: JSON.stringify({ scores: mergedList, updatedAt: Date.now() })
      });
    }catch(e){}
  }

  window.sparkSubmitLeaderboardScore = async function(score, studentName){
    var numScore = Number(score);
    if(isNaN(numScore)) return;
    var id = getStudentId();
    var name = (studentName && String(studentName).trim()) || ("Student (" + id.slice(-4) + ")");
    var current = await fetchCloudScores();
    var found = false;
    current = current.map(function(row){
      if(row.id === id){
        found = true;
        return {
          id: id,
          name: name,
          score: Math.max(Number(row.score) || 0, numScore),
          updatedAt: Date.now()
        };
      }
      return row;
    });
    if(!found){
      current.push({
        id: id,
        name: name,
        score: numScore,
        updatedAt: Date.now()
      });
    }
    var sorted = sortScores(current).slice(0, 50);
    await pushCloudScores(sorted);
    renderIntoLeaderboardTargets(sorted);
    return sorted;
  };

  function renderIntoLeaderboardTargets(list){
    var topHtml = list.slice(0, 15).map(function(row, idx){
      return '<div style="display:flex;justify-content:space-between;padding:6px 8px;border-bottom:1px solid rgba(148,163,184,0.2);font-size:12px;">' +
        '<span><b>#' + (idx + 1) + '</b> ' + escapeHtml(row.name || row.id) + '</span>' +
        '<b>' + (Number(row.score) || 0) + ' pts</b>' +
      '</div>';
    }).join("") || '<div style="padding:8px;font-size:12px;">No scores yet.</div>';

    var targets = document.querySelectorAll('[id*="leaderboard" i], [class*="leaderboard" i], [data-leaderboard]');
    targets.forEach(function(el){
      if(el.tagName === "BUTTON" || el.tagName === "A") return;
      if(el.dataset.spLbLocked) return;
      var box = el.querySelector("[data-sp-lb-list]");
      if(!box){
        box = document.createElement("div");
        box.setAttribute("data-sp-lb-list", "1");
        el.appendChild(box);
      }
      box.innerHTML = topHtml;
    });
  }

  function escapeHtml(s){
    return String(s).replace(/[&<>"']/g, function(m){
      return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m];
    });
  }

  window.sparkRefreshLeaderboard = async function(){
    var list = await fetchCloudScores();
    renderIntoLeaderboardTargets(list);
    return list;
  };

  document.addEventListener("click", function(e){
    var t = e.target;
    if(!t) return;
    var btn = t.closest("button, a, [role='button'], div, span");
    if(!btn) return;
    var txt = (btn.innerText || "").toLowerCase();
    if(txt.indexOf("leaderboard") !== -1){
      setTimeout(function(){ window.sparkRefreshLeaderboard(); }, 150);
    }
  }, true);

  window.sparkRefreshLeaderboard();
})();
</script>
<!-- SPARK_GLOBAL_LB_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", lb_code + "\n</body>", 1)
else:
    html = html + lb_code

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add shared leaderboard sync support via live_app.js" && git push')
print("🏆 SHARED LEADERBOARD SYNC PUSHED! v=", ver)
