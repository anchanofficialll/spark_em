import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_TEACHER_ATT_PROFILE_START -->.*?<!-- SPARK_TEACHER_ATT_PROFILE_END -->', '', html, flags=re.S)

feature_block = r"""
<!-- SPARK_TEACHER_ATT_PROFILE_START -->
<style id="sparkTeacherProfileCss">
  .sp-teacher-inline-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    margin-left: 8px;
    padding: 7px 12px;
    border-radius: 10px;
    border: 1.5px solid #38bdf8;
    background: linear-gradient(135deg, #0f172a, #1e293b);
    color: #e0f2fe;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
    pointer-events: auto;
    touch-action: manipulation;
  }

  #spTeacherModal {
    position: fixed;
    inset: 0;
    z-index: 2147483645;
    display: none;
    align-items: center;
    justify-content: center;
    padding: 16px;
    background: rgba(2, 6, 23, 0.88);
    backdrop-filter: blur(6px);
  }
  #spTeacherModal.open {
    display: flex;
  }
  .sp-t-card {
    width: 100%;
    max-width: 430px;
    max-height: 86vh;
    overflow-y: auto;
    background: #0f172a;
    color: #f8fafc;
    border: 1.5px solid #38bdf8;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.8);
  }
  .sp-t-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(148, 163, 184, 0.25);
    padding-bottom: 10px;
    margin-bottom: 12px;
  }
  .sp-t-head h3 {
    margin: 0;
    font-size: 17px;
    font-weight: 900;
    color: #38bdf8;
  }
  .sp-t-close {
    border: none;
    background: #1e293b;
    color: #cbd5e1;
    border-radius: 8px;
    padding: 6px 10px;
    font-weight: 800;
    cursor: pointer;
  }
  .sp-t-box {
    background: #1e293b;
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 12px;
  }
  .sp-t-input {
    width: 100%;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid #475569;
    background: #0b1324;
    color: #ffffff;
    font-size: 13px;
    box-sizing: border-box;
    margin: 6px 0 10px;
  }
  .sp-t-btn {
    padding: 9px 13px;
    border: none;
    border-radius: 10px;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
    margin-right: 6px;
    margin-top: 4px;
  }
  .sp-t-btn.primary { background: #0284c7; color: #ffffff; }
  .sp-t-btn.success { background: #16a34a; color: #ffffff; }
  .sp-t-btn.warn { background: #d97706; color: #ffffff; }
  .sp-t-btn.danger { background: #dc2626; color: #ffffff; }

  .sp-att-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 10px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.18);
    font-size: 13px;
  }

  /* Slide-in Profile Drawer */
  #spProfileBackdrop {
    position: fixed;
    inset: 0;
    z-index: 2147483644;
    background: rgba(2, 6, 23, 0.65);
    display: none;
  }
  #spProfileBackdrop.open {
    display: block;
  }
  #spProfileDrawer {
    position: fixed;
    top: 0;
    right: 0;
    width: 84%;
    max-width: 330px;
    height: 100vh;
    z-index: 2147483646;
    background: linear-gradient(170deg, #0b1326 0%, #111f3d 100%);
    color: #f8fafc;
    border-left: 1.5px solid #38bdf8;
    box-shadow: -16px 0 40px rgba(0, 0, 0, 0.75);
    transform: translateX(100%);
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1);
    padding: 18px 16px;
    box-sizing: border-box;
    overflow-y: auto;
  }
  #spProfileDrawer.open {
    transform: translateX(0);
  }
  .sp-prof-card {
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 12px;
  }
  .sp-prof-stat-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-top: 8px;
  }
  .sp-prof-stat {
    background: #0f172a;
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px;
    padding: 8px;
    text-align: center;
  }
  .sp-prof-stat b {
    display: block;
    font-size: 16px;
    color: #38bdf8;
  }
  .sp-prof-stat span {
    font-size: 11px;
    color: #94a3b8;
  }
</style>

<!-- Teacher Session & Admin Approval Modal -->
<div id="spTeacherModal" role="dialog" aria-modal="true">
  <div class="sp-t-card">
    <div class="sp-t-head">
      <h3>Teacher Attendance Session</h3>
      <button type="button" class="sp-t-close" onclick="sparkCloseTeacherModal()">Close</button>
    </div>
    <div id="spTeacherModalBody"></div>
  </div>
</div>

<!-- Slide-to-View Profile Drawer -->
<div id="spProfileBackdrop" onclick="sparkCloseProfileDrawer()"></div>
<aside id="spProfileDrawer" aria-label="Student Profile Drawer">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
    <strong style="font-size:16px;color:#38bdf8;">Student Profile</strong>
    <button type="button" class="sp-t-close" onclick="sparkCloseProfileDrawer()">✕</button>
  </div>
  <div id="spProfileDrawerBody"></div>
</aside>

<script>
(function(){
  var TEACHER_REQ_KEY = "spark_em_teacher_requests_v1";
  var TEACHER_ACTIVE_KEY = "spark_em_active_teacher_v1";
  var ATTENDANCE_DB_KEY = "spark_em_attendance_records_v1";
  var ADMIN_PIN = "0707";

  function readJson(k, fb){
    try{
      var r = localStorage.getItem(k);
      return r ? JSON.parse(r) : fb;
    }catch(e){ return fb; }
  }
  function writeJson(k, v){
    try{ localStorage.setItem(k, JSON.stringify(v)); }catch(e){}
  }

  function getStudentName(){
    return (
      localStorage.getItem("spark_em_single_student_name_v1") ||
      localStorage.getItem("spark_student_name") ||
      localStorage.getItem("studentName") ||
      "Student"
    ).trim();
  }

  function getTodayKey(){
    var d = new Date();
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  function getStudentAttendanceSummary(studentName){
    var db = readJson(ATTENDANCE_DB_KEY, {});
    var dates = Object.keys(db);
    var total = 0, present = 0;
    dates.forEach(function(dt){
      var dayMap = db[dt] || {};
      if(dayMap[studentName] === "P" || dayMap[studentName] === "A"){
        total++;
        if(dayMap[studentName] === "P") present++;
      }
    });
    var pct = total ? Math.round((present / total) * 100) : 0;
    return { total: total, present: present, pct: pct };
  }

  // 1. Place "Teacher Portal" button right beside existing Attendance options
  function injectTeacherOptionBesideAttendance(){
    var candidates = document.querySelectorAll("button, a, [role='button'], div, span, label, h2, h3");
    candidates.forEach(function(el){
      if(el.closest && (el.closest("#spTeacherModal") || el.closest("#spProfileDrawer"))) return;
      if(el.dataset.spTeacherAttached) return;
      var txt = (el.textContent || "").trim();
      if(!txt || txt.length > 40) return;
      if(/\battendance\b/i.test(txt)){
        var parent = el.parentElement;
        if(!parent || parent.querySelector(".sp-teacher-inline-btn")) return;
        el.dataset.spTeacherAttached = "1";
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "sp-teacher-inline-btn";
        btn.textContent = "Teacher Portal";
        btn.onclick = function(ev){
          ev.preventDefault();
          ev.stopPropagation();
          window.sparkOpenTeacherModal();
        };
        el.insertAdjacentElement("afterend", btn);
      }
    });
  }

  // 2. Teacher Session + Admin Approval Workflow
  window.sparkOpenTeacherModal = function(){
    renderTeacherModal();
    var m = document.getElementById("spTeacherModal");
    if(m) m.classList.add("open");
  };

  window.sparkCloseTeacherModal = function(){
    var m = document.getElementById("spTeacherModal");
    if(m) m.classList.remove("open");
  };

  window.sparkRequestTeacherAccess = function(){
    var inp = document.getElementById("spTeacherNameInput");
    var tName = (inp && inp.value || "").trim();
    if(tName.length < 2){
      alert("Please enter Teacher Name first.");
      return;
    }
    var reqs = readJson(TEACHER_REQ_KEY, {});
    var id = tName.toLowerCase().replace(/[^a-z0-9_]/g, "_");
    if(!reqs[id]){
      reqs[id] = { id: id, name: tName, status: "pending", requestedAt: Date.now() };
    } else if(reqs[id].status !== "approved"){
      reqs[id].status = "pending";
      reqs[id].name = tName;
    }
    writeJson(TEACHER_REQ_KEY, reqs);
    localStorage.setItem(TEACHER_ACTIVE_KEY, id);
    renderTeacherModal();
  };

  window.sparkAdminApproveTeacher = function(teacherId, approve){
    var pin = prompt("Enter Admin PIN to " + (approve ? "Approve" : "Reject") + " Teacher:");
    if(pin !== ADMIN_PIN){
      alert("Invalid Admin PIN!");
      return;
    }
    var reqs = readJson(TEACHER_REQ_KEY, {});
    if(reqs[teacherId]){
      reqs[teacherId].status = approve ? "approved" : "rejected";
      reqs[teacherId].reviewedAt = Date.now();
      writeJson(TEACHER_REQ_KEY, reqs);
      if(approve){
        localStorage.setItem(TEACHER_ACTIVE_KEY, teacherId);
      }
    }
    renderTeacherModal();
  };

  window.sparkMarkStudentAttendance = function(studentName, status){
    var today = getTodayKey();
    var db = readJson(ATTENDANCE_DB_KEY, {});
    if(!db[today]) db[today] = {};
    db[today][studentName] = status;
    writeJson(ATTENDANCE_DB_KEY, db);
    renderTeacherModal();
  };

  window.sparkAddStudentToRoll = function(){
    var inp = document.getElementById("spNewRollStudent");
    var sName = (inp && inp.value || "").trim();
    if(!sName) return;
    var today = getTodayKey();
    var db = readJson(ATTENDANCE_DB_KEY, {});
    if(!db[today]) db[today] = {};
    if(!db[today][sName]) db[today][sName] = "P";
    writeJson(ATTENDANCE_DB_KEY, db);
    inp.value = "";
    renderTeacherModal();
  };

  function getAllKnownStudents(){
    var set = {};
    var cur = getStudentName();
    if(cur) set[cur] = true;
    var db = readJson(ATTENDANCE_DB_KEY, {});
    Object.keys(db).forEach(function(dt){
      Object.keys(db[dt] || {}).forEach(function(st){ set[st] = true; });
    });
    return Object.keys(set);
  }

  function renderTeacherModal(){
    var body = document.getElementById("spTeacherModalBody");
    if(!body) return;
    var reqs = readJson(TEACHER_REQ_KEY, {});
    var activeId = localStorage.getItem(TEACHER_ACTIVE_KEY) || "";
    var activeRec = reqs[activeId] || null;
    var reqList = Object.values(reqs);

    var html = "";

    if(activeRec && activeRec.status === "approved"){
      var today = getTodayKey();
      var db = readJson(ATTENDANCE_DB_KEY, {});
      var todayMap = db[today] || {};
      var students = getAllKnownStudents();

      html += '<div class="sp-t-box">' +
        '<div style="font-size:12px;color:#4ade80;font-weight:800;">✓ Approved Teacher Session: ' + escapeHtml(activeRec.name) + '</div>' +
        '<div style="font-size:11px;color:#94a3b8;margin-top:2px;">Date: ' + today + '</div>' +
      '</div>';

      html += '<div class="sp-t-box">' +
        '<div style="font-size:13px;font-weight:800;margin-bottom:8px;">Mark Daily Attendance</div>' +
        '<div style="display:flex;gap:6px;margin-bottom:8px;">' +
          '<input id="spNewRollStudent" class="sp-t-input" style="margin:0;" type="text" placeholder="Add student name..." />' +
          '<button type="button" class="sp-t-btn primary" style="margin:0;white-space:nowrap;" onclick="sparkAddStudentToRoll()">+ Add</button>' +
        '</div>';

      students.forEach(function(st){
        var stVal = todayMap[st] || "-";
        var summ = getStudentAttendanceSummary(st);
        html += '<div class="sp-att-row">' +
          '<div><b>' + escapeHtml(st) + '</b><br><span style="font-size:11px;color:#94a3b8;">Attendance: ' + summ.pct + '% (' + summ.present + '/' + summ.total + ')</span></div>' +
          '<div>' +
            '<button type="button" class="sp-t-btn ' + (stVal === "P" ? "success" : "primary") + '" onclick="sparkMarkStudentAttendance(\'' + escapeJs(st) + '\', \'P\')">Present</button>' +
            '<button type="button" class="sp-t-btn ' + (stVal === "A" ? "danger" : "warn") + '" onclick="sparkMarkStudentAttendance(\'' + escapeJs(st) + '\', \'A\')">Absent</button>' +
          '</div>' +
        '</div>';
      });
      html += '</div>';
    } else {
      html += '<div class="sp-t-box">' +
        '<div style="font-size:13px;font-weight:800;margin-bottom:4px;">Teacher Access Request</div>' +
        '<div style="font-size:12px;color:#cbd5e1;">Teacher session opens only after Admin approval.</div>' +
        '<input id="spTeacherNameInput" class="sp-t-input" type="text" placeholder="Enter Teacher Name" value="' + (activeRec ? escapeHtml(activeRec.name) : "") + '" />' +
        '<button type="button" class="sp-t-btn primary" onclick="sparkRequestTeacherAccess()">Request Admin Approval</button>';

      if(activeRec){
        var badgeColor = activeRec.status === "rejected" ? "#f87171" : "#fbbf24";
        html += '<div style="margin-top:8px;font-size:12px;font-weight:800;color:' + badgeColor + ';">Status: ' + activeRec.status.toUpperCase() + ' (Waiting for Admin approval)</div>';
      }
      html += '</div>';
    }

    // Admin Approval Queue Section
    if(reqList.length > 0){
      html += '<div class="sp-t-box">' +
        '<div style="font-size:13px;font-weight:800;color:#fcd34d;margin-bottom:6px;">Admin Approval Panel</div>';
      reqList.forEach(function(r){
        html += '<div class="sp-att-row">' +
          '<div><b>' + escapeHtml(r.name) + '</b><br><span style="font-size:11px;color:#94a3b8;">Status: ' + r.status.toUpperCase() + '</span></div>' +
          '<div>' +
            '<button type="button" class="sp-t-btn success" onclick="sparkAdminApproveTeacher(\'' + escapeJs(r.id) + '\', true)">Approve</button>' +
            '<button type="button" class="sp-t-btn danger" onclick="sparkAdminApproveTeacher(\'' + escapeJs(r.id) + '\', false)">Reject</button>' +
          '</div>' +
        '</div>';
      });
      html += '</div>';
    }

    body.innerHTML = html;
  }

  // 3. Slide-to-View Profile Drawer (Swipe from right edge OR tap header profile chip)
  window.sparkOpenProfileDrawer = function(){
    renderProfileDrawer();
    var bd = document.getElementById("spProfileBackdrop");
    var dr = document.getElementById("spProfileDrawer");
    if(bd) bd.classList.add("open");
    if(dr) dr.classList.add("open");
  };

  window.sparkCloseProfileDrawer = function(){
    var bd = document.getElementById("spProfileBackdrop");
    var dr = document.getElementById("spProfileDrawer");
    if(bd) bd.classList.remove("open");
    if(dr) dr.classList.remove("open");
  };

  function renderProfileDrawer(){
    var body = document.getElementById("spProfileDrawerBody");
    if(!body) return;
    var name = getStudentName();
    var summ = getStudentAttendanceSummary(name);
    var pts = localStorage.getItem("spark_points") || localStorage.getItem("points") || localStorage.getItem("score") || "0";
    var coins = localStorage.getItem("spark_coins") || localStorage.getItem("coins") || "0";

    body.innerHTML =
      '<div class="sp-prof-card">' +
        '<div style="font-size:18px;font-weight:900;color:#ffffff;">' + escapeHtml(name) + '</div>' +
        '<div style="font-size:12px;color:#94a3b8;margin-top:2px;">Electronic Mechanic • ITI Trainee</div>' +
        '<div class="sp-prof-stat-grid">' +
          '<div class="sp-prof-stat"><b>' + summ.pct + '%</b><span>Attendance (' + summ.present + '/' + summ.total + ')</span></div>' +
          '<div class="sp-prof-stat"><b>' + escapeHtml(pts) + '</b><span>Points</span></div>' +
          '<div class="sp-prof-stat"><b>' + escapeHtml(coins) + '</b><span>Coins</span></div>' +
          '<div class="sp-prof-stat"><b>Active</b><span>Status</span></div>' +
        '</div>' +
      '</div>' +
      '<div class="sp-prof-card">' +
        '<div style="font-size:13px;font-weight:800;margin-bottom:8px;">Quick Actions</div>' +
        '<button type="button" class="sp-t-btn primary" style="width:100%;margin-bottom:8px;" onclick="sparkCloseProfileDrawer();sparkOpenTeacherModal();">Open Teacher Attendance Portal</button>' +
      '</div>';
  }

  // Touch swipe detection (swipe left from right side to open profile; swipe right to close)
  var touchStartX = 0, touchStartY = 0;
  document.addEventListener("touchstart", function(e){
    if(!e.touches || !e.touches[0]) return;
    touchStartX = e.touches[0].clientX;
    touchStartY = e.touches[0].clientY;
  }, { passive: true });

  document.addEventListener("touchend", function(e){
    if(!e.changedTouches || !e.changedTouches[0]) return;
    var dx = e.changedTouches[0].clientX - touchStartX;
    var dy = Math.abs(e.changedTouches[0].clientY - touchStartY);
    if(dy > 60) return;
    if(touchStartX > window.innerWidth - 55 && dx < -55){
      window.sparkOpenProfileDrawer();
    } else if(dx > 70){
      var dr = document.getElementById("spProfileDrawer");
      if(dr && dr.classList.contains("open")){
        window.sparkCloseProfileDrawer();
      }
    }
  }, { passive: true });

  function escapeHtml(s){
    return String(s || "").replace(/[&<>"']/g, function(m){
      return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m];
    });
  }
  function escapeJs(s){
    return String(s || "").replace(/\\/g, "\\\\").replace(/'/g, "\\'");
  }

  injectTeacherOptionBesideAttendance();
  setInterval(injectTeacherOptionBesideAttendance, 1200);
})();
</script>
<!-- SPARK_TEACHER_ATT_PROFILE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", feature_block + "\n</body>", 1)
else:
    html = html + feature_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Admin-approved Teacher Attendance session and slide-in Profile drawer" && git push')
print("📋 TEACHER ATTENDANCE & SLIDE PROFILE PUSHED! v=", ver)
