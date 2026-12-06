import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_MAG_DRAWER_START -->.*?<!-- SPARK_MAG_DRAWER_END -->', '', html, flags=re.S)

mag_drawer_block = r"""
<!-- SPARK_MAG_DRAWER_START -->
<style id="sparkMagDrawerCss">
  #spMagBackdrop {
    position: fixed;
    inset: 0;
    z-index: 2147483644;
    background: rgba(15, 23, 42, 0.52);
    display: none;
  }
  #spMagBackdrop.open {
    display: block;
  }

  #spMagDrawer {
    position: fixed;
    top: 0;
    left: 0;
    width: 84%;
    max-width: 340px;
    height: 100vh;
    z-index: 2147483646;
    background: #ffffff;
    color: #0f172a;
    box-shadow: 12px 0 36px rgba(15, 23, 42, 0.35);
    transform: translateX(-100%);
    transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1);
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  #spMagDrawer.open {
    transform: translateX(0);
  }

  .sp-mag-top {
    background: #facc15;
    color: #111827;
    padding: 18px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .sp-mag-user {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .sp-mag-avatar {
    width: 38px;
    height: 38px;
    border-radius: 999px;
    background: #111827;
    color: #facc15;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 15px;
    flex-shrink: 0;
  }
  .sp-mag-name {
    font-size: 14px;
    font-weight: 800;
    color: #111827;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .sp-mag-sub {
    font-size: 11px;
    font-weight: 600;
    color: #334155;
  }
  .sp-mag-action {
    border: none;
    background: rgba(255, 255, 255, 0.72);
    color: #111827;
    border-radius: 999px;
    padding: 6px 10px;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
    flex-shrink: 0;
  }

  .sp-mag-list {
    padding: 8px 0;
    flex: 1;
  }
  .sp-mag-item {
    width: 100%;
    border: none;
    background: transparent;
    color: #0f172a;
    padding: 13px 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    text-align: left;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    border-bottom: 1px solid #f1f5f9;
  }
  .sp-mag-item:hover, .sp-mag-item:active {
    background: #f8fafc;
  }
  .sp-mag-item-left {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .sp-mag-badge {
    width: 22px;
    font-weight: 900;
    font-size: 13px;
    color: #0f172a;
    text-align: center;
  }
  .sp-mag-meta {
    font-size: 12px;
    font-weight: 700;
    color: #64748b;
    margin-right: 6px;
  }
  .sp-mag-chev {
    color: #94a3b8;
    font-size: 16px;
    font-weight: 700;
  }

  .sp-mag-trigger {
    border: 1px solid rgba(250, 204, 21, 0.65);
    background: #facc15;
    color: #111827;
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12px;
    font-weight: 900;
    cursor: pointer;
  }
</style>

<div id="spMagBackdrop" onclick="sparkCloseMagDrawer()"></div>
<aside id="spMagDrawer" aria-label="Navigation and Profile Drawer">
  <div class="sp-mag-top">
    <div class="sp-mag-user">
      <div id="spMagAvatar" class="sp-mag-avatar">S</div>
      <div style="min-width:0;">
        <div id="spMagUserName" class="sp-mag-name">Student</div>
        <div id="spMagUserSub" class="sp-mag-sub">Electronic Mechanic</div>
      </div>
    </div>
    <button type="button" class="sp-mag-action" onclick="sparkCloseMagDrawer()">Close</button>
  </div>
  <div id="spMagDrawerBody" class="sp-mag-list"></div>
</aside>

<script>
(function(){
  function getCurrentStudentName(){
    return (
      localStorage.getItem("spark_em_single_student_name_v1") ||
      localStorage.getItem("spark_student_name") ||
      localStorage.getItem("studentName") ||
      "Student"
    ).trim();
  }

  function getCoinsCount(){
    var keys = ["spark_coins", "coins", "spark_em_coins", "userCoins"];
    for(var i = 0; i < keys.length; i++){
      var v = localStorage.getItem(keys[i]);
      if(v !== null && v !== "" && !isNaN(Number(v))) return Number(v);
    }
    return 0;
  }

  function getPointsCount(){
    var keys = ["points", "spark_points", "score", "spark_score"];
    for(var i = 0; i < keys.length; i++){
      var v = localStorage.getItem(keys[i]);
      if(v !== null && v !== "" && !isNaN(Number(v))) return Number(v);
    }
    return 0;
  }

  function getAttendancePct(){
    try{
      var db = JSON.parse(localStorage.getItem("spark_em_attendance_records_v1") || "{}");
      var st = getCurrentStudentName();
      var total = 0, present = 0;
      Object.keys(db).forEach(function(dt){
        var row = db[dt] || {};
        if(row[st] === "P" || row[st] === "A"){
          total++;
          if(row[st] === "P") present++;
        }
      });
      return total ? Math.round((present / total) * 100) + "%" : "0%";
    }catch(e){
      return "0%";
    }
  }

  function renderMagDrawer(){
    var name = getCurrentStudentName() || "Student";
    var av = document.getElementById("spMagAvatar");
    var nm = document.getElementById("spMagUserName");
    var body = document.getElementById("spMagDrawerBody");
    if(av) av.textContent = name.charAt(0).toUpperCase() || "S";
    if(nm) nm.textContent = name;
    if(!body) return;

    var items = [
      {
        badge: "P",
        label: "Profile & Attendance",
        meta: getAttendancePct(),
        onClick: function(){
          sparkCloseMagDrawer();
          if(typeof window.sparkOpenProfileDrawer === "function"){
            window.sparkOpenProfileDrawer();
          }
        }
      },
      {
        badge: "C",
        label: "Coins Balance",
        meta: String(getCoinsCount()),
        onClick: function(){ sparkCloseMagDrawer(); }
      },
      {
        badge: "⚡",
        label: "Points Earned",
        meta: String(getPointsCount()),
        onClick: function(){ sparkCloseMagDrawer(); }
      },
      {
        badge: "T",
        label: "Teacher Attendance Session",
        meta: "Approval",
        onClick: function(){
          sparkCloseMagDrawer();
          if(typeof window.sparkOpenTeacherModal === "function"){
            window.sparkOpenTeacherModal();
          }
        }
      },
      {
        badge: "✎",
        label: "Edit Student Name",
        meta: "",
        onClick: function(){
          sparkCloseMagDrawer();
          var next = prompt("Enter student name:", name);
          if(next && next.trim().length >= 2){
            var clean = next.trim().slice(0, 40);
            localStorage.setItem("spark_em_single_student_name_v1", clean);
            localStorage.setItem("spark_student_name", clean);
            localStorage.setItem("studentName", clean);
            renderMagDrawer();
          }
        }
      }
    ];

    body.innerHTML = "";
    items.forEach(function(it){
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "sp-mag-item";
      btn.innerHTML =
        '<span class="sp-mag-item-left"><span class="sp-mag-badge">' + it.badge + '</span><span>' + it.label + '</span></span>' +
        '<span>' + (it.meta ? '<span class="sp-mag-meta">' + it.meta + '</span>' : '') + '<span class="sp-mag-chev">›</span></span>';
      btn.onclick = it.onClick;
      body.appendChild(btn);
    });
  }

  window.sparkOpenMagDrawer = function(){
    renderMagDrawer();
    var bd = document.getElementById("spMagBackdrop");
    var dr = document.getElementById("spMagDrawer");
    if(bd) bd.classList.add("open");
    if(dr) dr.classList.add("open");
  };

  window.sparkCloseMagDrawer = function(){
    var bd = document.getElementById("spMagBackdrop");
    var dr = document.getElementById("spMagDrawer");
    if(bd) bd.classList.remove("open");
    if(dr) dr.classList.remove("open");
  };

  // Add Menu trigger button inside header if available
  function ensureMenuTrigger(){
    var hdrRight = document.querySelector("#spJoshHeader .sp-josh-right");
    if(hdrRight && !document.getElementById("spMagMenuBtn")){
      var b = document.createElement("button");
      b.id = "spMagMenuBtn";
      b.type = "button";
      b.className = "sp-mag-trigger";
      b.textContent = "☰ Menu";
      b.onclick = function(e){
        e.preventDefault();
        e.stopPropagation();
        window.sparkOpenMagDrawer();
      };
      hdrRight.insertBefore(b, hdrRight.firstChild);
    }
  }

  // Left-edge swipe right to open, swipe left to close
  var sx = 0, sy = 0;
  document.addEventListener("touchstart", function(e){
    if(!e.touches || !e.touches[0]) return;
    sx = e.touches[0].clientX;
    sy = e.touches[0].clientY;
  }, { passive: true });

  document.addEventListener("touchend", function(e){
    if(!e.changedTouches || !e.changedTouches[0]) return;
    var dx = e.changedTouches[0].clientX - sx;
    var dy = Math.abs(e.changedTouches[0].clientY - sy);
    if(dy > 60) return;
    if(sx < 40 && dx > 55){
      window.sparkOpenMagDrawer();
    } else if(dx < -65){
      var dr = document.getElementById("spMagDrawer");
      if(dr && dr.classList.contains("open")){
        window.sparkCloseMagDrawer();
      }
    }
  }, { passive: true });

  ensureMenuTrigger();
  setInterval(ensureMenuTrigger, 1200);
})();
</script>
<!-- SPARK_MAG_DRAWER_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", mag_drawer_block + "\n</body>", 1)
else:
    html = html + mag_drawer_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add magazine-style yellow-header slide drawer for profile and menu" && git push')
print("💛 MAGAZINE SLIDE DRAWER PUSHED! v=", ver)
