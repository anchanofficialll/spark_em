import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Clean old blocks that we are upgrading
for tag in [
    r'<!-- SPARK_TEACHER_ATT_PROFILE_START -->.*?<!-- SPARK_TEACHER_ATT_PROFILE_END -->',
    r'<!-- SPARK_MAG_DRAWER_START -->.*?<!-- SPARK_MAG_DRAWER_END -->',
    r'<!-- SPARK_ADMIN_SFX_START -->.*?<!-- SPARK_ADMIN_SFX_END -->',
    r'<!-- SPARK_GENZ_UPGRADE_START -->.*?<!-- SPARK_GENZ_UPGRADE_END -->',
]:
    html = re.sub(tag, '', html, flags=re.S)

genz_upgrade = r"""
<!-- SPARK_GENZ_UPGRADE_START -->
<style id="sparkGenZProCss">
  :root {
    --gz-bg: #070b14;
    --gz-surface: #0f172a;
    --gz-surface-2: #162036;
    --gz-border: rgba(56, 189, 248, 0.26);
    --gz-cyan: #22d3ee;
    --gz-violet: #a855f7;
    --gz-lime: #4ade80;
    --gz-amber: #fbbf24;
    --gz-text: #f8fafc;
    --gz-muted: #94a3b8;
  }

  body.sp-josh-active {
    background: radial-gradient(circle at 80% 0%, rgba(168, 85, 247, 0.14), transparent 45%),
                radial-gradient(circle at 12% 15%, rgba(34, 211, 238, 0.14), transparent 48%),
                var(--gz-bg) !important;
    color: var(--gz-text) !important;
  }

  /* Move sound/status pill from top-right to bottom-right cleanly */
  #spUserPill, #spGenZAudioBadge {
    position: fixed !important;
    top: auto !important;
    bottom: 14px !important;
    right: 14px !important;
    left: auto !important;
    z-index: 2147483635 !important;
    background: rgba(15, 23, 42, 0.92) !important;
    color: #e2e8f0 !important;
    border: 1px solid rgba(34, 211, 238, 0.45) !important;
    border-radius: 999px !important;
    padding: 6px 12px !important;
    font-size: 11px !important;
    font-weight: 800 !important;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.45) !important;
    cursor: pointer !important;
  }

  #spMagBackdrop {
    position: fixed;
    inset: 0;
    z-index: 2147483644;
    background: rgba(2, 6, 23, 0.68);
    backdrop-filter: blur(4px);
    display: none;
  }
  #spMagBackdrop.open {
    display: block;
  }

  /* Gen-Z + Pro Slide Drawer */
  #spMagDrawer {
    position: fixed;
    top: 0;
    left: 0;
    width: 85%;
    max-width: 345px;
    height: 100vh;
    z-index: 2147483646;
    background: linear-gradient(180deg, #0c1426 0%, #080d19 100%);
    color: var(--gz-text);
    border-right: 1px solid var(--gz-border);
    box-shadow: 16px 0 44px rgba(0, 0, 0, 0.72);
    transform: translateX(-100%);
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  #spMagDrawer.open {
    transform: translateX(0);
  }

  .gz-prof-hero {
    padding: 18px 16px 16px;
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.16), rgba(168, 85, 247, 0.16));
    border-bottom: 1px solid var(--gz-border);
  }
  .gz-prof-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .gz-prof-identity {
    display: flex;
    align-items: center;
    gap: 11px;
    min-width: 0;
  }
  .gz-avatar {
    width: 42px;
    height: 42px;
    border-radius: 14px;
    background: linear-gradient(135deg, var(--gz-cyan), var(--gz-violet));
    color: #050814;
    font-weight: 900;
    font-size: 17px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .gz-name {
    font-size: 15px;
    font-weight: 900;
    color: #ffffff;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .gz-tag {
    display: inline-block;
    margin-top: 2px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.4px;
    color: var(--gz-cyan);
    text-transform: uppercase;
  }
  .gz-close-btn {
    border: 1px solid rgba(148, 163, 184, 0.3);
    background: rgba(15, 23, 42, 0.85);
    color: #e2e8f0;
    border-radius: 10px;
    padding: 6px 10px;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
  }

  .gz-mini-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-top: 14px;
  }
  .gz-mini-box {
    background: rgba(15, 23, 42, 0.88);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 11px;
    padding: 8px 6px;
    text-align: center;
  }
  .gz-mini-box b {
    display: block;
    font-size: 13px;
    font-weight: 900;
    color: #ffffff;
  }
  .gz-mini-box span {
    font-size: 10px;
    color: var(--gz-muted);
    font-weight: 700;
  }

  .gz-menu-list {
    padding: 10px 12px 18px;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .gz-menu-item {
    width: 100%;
    border: 1px solid rgba(148, 163, 184, 0.16);
    background: rgba(15, 23, 42, 0.78);
    color: #f1f5f9;
    border-radius: 12px;
    padding: 12px 13px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    text-align: left;
  }
  .gz-menu-item:active {
    transform: scale(0.99);
    border-color: var(--gz-cyan);
  }
  .gz-menu-left {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .gz-pill-badge {
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 999px;
    background: rgba(34, 211, 238, 0.14);
    color: var(--gz-cyan);
  }

  /* Teacher Portal Modal */
  #spTeacherModal {
    position: fixed;
    inset: 0;
    z-index: 2147483647;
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
  .gz-t-card {
    width: 100%;
    max-width: 430px;
    max-height: 86vh;
    overflow-y: auto;
    background: #0d1526;
    color: #f8fafc;
    border: 1.5px solid rgba(34, 211, 238, 0.45);
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.85);
  }
  .gz-t-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 10px;
    margin-bottom: 12px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.2);
  }
  .gz-t-panel {
    background: rgba(15, 23, 42, 0.9);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 13px;
    padding: 12px;
    margin-bottom: 12px;
  }
  .gz-t-input {
    width: 100%;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: #070c17;
    color: #ffffff;
    font-size: 13px;
    box-sizing: border-box;
    margin-top: 6px;
  }
  .gz-t-btn {
    border: none;
    border-radius: 10px;
    padding: 9px 12px;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
    margin-top: 8px;
    margin-right: 6px;
  }
  .gz-t-btn.cyan { background: #06b6d4; color: #04101e; }
  .gz-t-btn.green { background: #22c55e; color: #05160c; }
  .gz-t-btn.amber { background: #f59e0b; color: #181003; }
  .gz-t-btn.red { background: #ef4444; color: #ffffff; }
  .gz-t-btn.ghost { background: #1e293b; color: #e2e8f0; }

  .gz-roll-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 4px;
    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
    font-size: 12px;
  }
</style>

<div id="spMagBackdrop" onclick="sparkCloseMagDrawer()"></div>
<aside id="spMagDrawer" aria-label="Gen-Z Student Profile Drawer">
  <div class="gz-prof-hero">
    <div class="gz-prof-top">
      <div class="gz-prof-identity">
        <div id="gzAvatar" class="gz-avatar">S</div>
        <div style="min-width:0;">
          <div id="gzStudentName" class="gz-name">Student</div>
          <div class="gz-tag">Electronic Mechanic • Gen-Z Pro</div>
        </div>
      </div>
      <button type="button" class="gz-close-btn" onclick="sparkCloseMagDrawer()">✕</button>
    </div>

    <div class="gz-mini-stats">
      <div class="gz-mini-box">
        <b id="gzAttStat">0%</b>
        <span>Attendance</span>
      </div>
      <div class="gz-mini-box">
        <b id="gzCoinsStat">0</b>
        <span>Coins</span>
      </div>
      <div class="gz-mini-box">
        <b id="gzPtsStat">0</b>
        <span>Points</span>
      </div>
    </div>
  </div>
  <div id="spMagDrawerBody" class="gz-menu-list"></div>
</aside>

<div id="spTeacherModal" role="dialog" aria-modal="true">
  <div class="gz-t-card">
    <div class="gz-t-head">
      <div>
        <div style="font-size:16px;font-weight:900;color:#22d3ee;">Teacher Attendance Portal</div>
        <div style="font-size:11px;color:#94a3b8;">Admin PIN Submit & Approval Required</div>
      </div>
      <button type="button" class="gz-t-btn ghost" style="margin:0;" onclick="sparkCloseTeacherModal()">Close</button>
    </div>
    <div id="spTeacherModalBody"></div>
  </div>
</div>

<script>
(function(){
  var TEACHER_REQ_KEY = "spark_em_teacher_requests_v1";
  var TEACHER_ACTIVE_KEY = "spark_em_active_teacher_v1";
  var ATTENDANCE_DB_KEY = "spark_em_attendance_records_v1";
  var SOUND_MUTED_KEY = "spark_em_soft_sound_muted_v1";
  var ADMIN_PIN = "0707";
  var audioCtx = null;

  // Soft, refined Gen-Z UI sound effect (replaces harsh/loud chimes)
  window.sparkPlaySoftSound = function(kind){
    try{
      if(localStorage.getItem(SOUND_MUTED_KEY) === "1") return;
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if(!Ctx) return;
      if(!audioCtx) audioCtx = new Ctx();
      if(audioCtx.state === "suspended" && audioCtx.resume){
        audioCtx.resume().catch(function(){});
      }
      var now = audioCtx.currentTime;
      var freq = (kind === "approve") ? 659.25 : (kind === "error" ? 261.63 : 523.25);
      var osc = audioCtx.createOscillator();
      var gain = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(0.0008, now);
      gain.gain.exponentialRampToValueAtTime(0.045, now + 0.012);
      gain.gain.exponentialRampToValueAtTime(0.0004, now + 0.11);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.12);
    }catch(e){}
  };

  // Backwards-compatible hook using soft sound
  window.sparkPlayAdminSound = function(type){
    window.sparkPlaySoftSound(type === "denied" ? "error" : "approve");
  };

  function mountBottomRightSoundPill(){
    if(!document.body) return;
    var badge = document.getElementById("spGenZAudioBadge");
    if(!badge){
      badge = document.createElement("button");
      badge.id = "spGenZAudioBadge";
      badge.type = "button";
      badge.onclick = function(e){
        e.preventDefault();
        e.stopPropagation();
        var muted = localStorage.getItem(SOUND_MUTED_KEY) === "1";
        localStorage.setItem(SOUND_MUTED_KEY, muted ? "0" : "1");
        updateSoundBadgeText();
        if(muted) window.sparkPlaySoftSound("tap");
      };
      document.body.appendChild(badge);
    }
    updateSoundBadgeText();
  }

  function updateSoundBadgeText(){
    var badge = document.getElementById("spGenZAudioBadge");
    if(!badge) return;
    var muted = localStorage.getItem(SOUND_MUTED_KEY) === "1";
    badge.textContent = muted ? "🔇 Soft SFX Off" : "🎧 Soft SFX On";
  }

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

  function getAttendancePct(){
    var db = readJson(ATTENDANCE_DB_KEY, {});
    var st = getStudentName();
    var total = 0, present = 0;
    Object.keys(db).forEach(function(dt){
      var val = (db[dt] || {})[st];
      if(val === "P" || val === "A"){
        total++;
        if(val === "P") present++;
      }
    });
    return total ? Math.round((present / total) * 100) + "%" : "0%";
  }

  function getNumByKeys(keys){
    for(var i = 0; i < keys.length; i++){
      var v = localStorage.getItem(keys[i]);
      if(v !== null && v !== "" && !isNaN(Number(v))) return Number(v);
    }
    return 0;
  }

  function renderDrawer(){
    var name = getStudentName() || "Student";
    var av = document.getElementById("gzAvatar");
    var nm = document.getElementById("gzStudentName");
    var attEl = document.getElementById("gzAttStat");
    var cEl = document.getElementById("gzCoinsStat");
    var pEl = document.getElementById("gzPtsStat");
    var body = document.getElementById("spMagDrawerBody");

    if(av) av.textContent = name.charAt(0).toUpperCase() || "S";
    if(nm) nm.textContent = name;
    if(attEl) attEl.textContent = getAttendancePct();
    if(cEl) cEl.textContent = String(getNumByKeys(["spark_coins", "coins", "spark_em_coins", "userCoins"]));
    if(pEl) pEl.textContent = String(getNumByKeys(["points", "spark_points", "score", "spark_score"]));
    if(!body) return;

    var tStatus = "Admin Gate";
    try{
      var reqs = readJson(TEACHER_REQ_KEY, {});
      var aid = localStorage.getItem(TEACHER_ACTIVE_KEY) || "";
      if(aid && reqs[aid]){
        tStatus = reqs[aid].status === "approved" ? "Approved" : "Pending";
      }
    }catch(e){}

    var items = [
      {
        icon: "📋",
        label: "Teacher Attendance Session",
        badge: tStatus,
        action: function(){
          window.sparkPlaySoftSound("tap");
          sparkCloseMagDrawer();
          window.sparkOpenTeacherModal();
        }
      },
      {
        icon: "✏️",
        label: "Update Student Name",
        badge: "Profile",
        action: function(){
          window.sparkPlaySoftSound("tap");
          var next = prompt("Enter student name:", name);
          if(next && next.trim().length >= 2){
            var clean = next.trim().slice(0, 40);
            localStorage.setItem("spark_em_single_student_name_v1", clean);
            localStorage.setItem("spark_student_name", clean);
            localStorage.setItem("studentName", clean);
            renderDrawer();
          }
        }
      },
      {
        icon: "🎧",
        label: "Toggle Soft Sound FX",
        badge: localStorage.getItem(SOUND_MUTED_KEY) === "1" ? "Off" : "On",
        action: function(){
          var muted = localStorage.getItem(SOUND_MUTED_KEY) === "1";
          localStorage.setItem(SOUND_MUTED_KEY, muted ? "0" : "1");
          updateSoundBadgeText();
          renderDrawer();
          if(muted) window.sparkPlaySoftSound("tap");
        }
      }
    ];

    body.innerHTML = "";
    items.forEach(function(it){
      var b = document.createElement("button");
      b.type = "button";
      b.className = "gz-menu-item";
      b.innerHTML =
        '<span class="gz-menu-left"><span>' + it.icon + '</span><span>' + it.label + '</span></span>' +
        '<span class="gz-pill-badge">' + escapeHtml(it.badge) + '</span>';
      b.onclick = it.action;
      body.appendChild(b);
    });
  }

  window.sparkOpenMagDrawer = function(){
    window.sparkPlaySoftSound("tap");
    renderDrawer();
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

  window.sparkOpenTeacherModal = function(){
    renderTeacherPortal();
    var m = document.getElementById("spTeacherModal");
    if(m) m.classList.add("open");
  };

  window.sparkCloseTeacherModal = function(){
    var m = document.getElementById("spTeacherModal");
    if(m) m.classList.remove("open");
  };

  window.sparkSubmitTeacherRequest = function(){
    var inp = document.getElementById("gzTeacherNameInp");
    var tName = (inp && inp.value || "").trim();
    if(tName.length < 2){
      window.sparkPlaySoftSound("error");
      alert("Enter Teacher Name first.");
      return;
    }
    var reqs = readJson(TEACHER_REQ_KEY, {});
    var id = tName.toLowerCase().replace(/[^a-z0-9_]/g, "_");
    reqs[id] = { id: id, name: tName, status: "pending", updatedAt: Date.now() };
    writeJson(TEACHER_REQ_KEY, reqs);
    localStorage.setItem(TEACHER_ACTIVE_KEY, id);
    window.sparkPlaySoftSound("tap");
    renderTeacherPortal();
  };

  // Direct Admin PIN submit inside Teacher Portal (no prompt needed)
  window.sparkAdminSubmitApproval = function(targetId){
    var pinInp = document.getElementById("gzAdminPinInp");
    var pin = (pinInp && pinInp.value || "").trim();
    if(pin !== ADMIN_PIN){
      window.sparkPlaySoftSound("error");
      alert("Wrong Admin PIN!");
      return;
    }
    var reqs = readJson(TEACHER_REQ_KEY, {});
    var id = targetId || localStorage.getItem(TEACHER_ACTIVE_KEY) || "";
    var nameInp = document.getElementById("gzTeacherNameInp");
    var typedName = (nameInp && nameInp.value || "").trim();

    if(!id && typedName){
      id = typedName.toLowerCase().replace(/[^a-z0-9_]/g, "_");
      reqs[id] = { id: id, name: typedName, status: "approved", updatedAt: Date.now() };
    } else if(reqs[id]){
      reqs[id].status = "approved";
      if(typedName) reqs[id].name = typedName;
      reqs[id].updatedAt = Date.now();
    } else {
      window.sparkPlaySoftSound("error");
      alert("Enter or select a Teacher request first.");
      return;
    }

    writeJson(TEACHER_REQ_KEY, reqs);
    localStorage.setItem(TEACHER_ACTIVE_KEY, id);
    window.sparkPlaySoftSound("approve");
    renderTeacherPortal();
  };

  window.sparkAdminRejectTeacher = function(targetId){
    var pinInp = document.getElementById("gzAdminPinInp");
    var pin = (pinInp && pinInp.value || "").trim();
    if(pin !== ADMIN_PIN){
      window.sparkPlaySoftSound("error");
      alert("Wrong Admin PIN!");
      return;
    }
    var reqs = readJson(TEACHER_REQ_KEY, {});
    if(reqs[targetId]){
      reqs[targetId].status = "rejected";
      reqs[targetId].updatedAt = Date.now();
      writeJson(TEACHER_REQ_KEY, reqs);
      window.sparkPlaySoftSound("tap");
      renderTeacherPortal();
    }
  };

  window.sparkMarkAttendanceRow = function(studentName, code){
    var today = getTodayKey();
    var db = readJson(ATTENDANCE_DB_KEY, {});
    if(!db[today]) db[today] = {};
    db[today][studentName] = code;
    writeJson(ATTENDANCE_DB_KEY, db);
    window.sparkPlaySoftSound("tap");
    renderTeacherPortal();
  };

  window.sparkAddAttendanceStudent = function(){
    var inp = document.getElementById("gzAddStudentInp");
    var sName = (inp && inp.value || "").trim();
    if(!sName) return;
    var today = getTodayKey();
    var db = readJson(ATTENDANCE_DB_KEY, {});
    if(!db[today]) db[today] = {};
    if(!db[today][sName]) db[today][sName] = "P";
    writeJson(ATTENDANCE_DB_KEY, db);
    inp.value = "";
    window.sparkPlaySoftSound("tap");
    renderTeacherPortal();
  };

  function getRoster(){
    var map = {};
    var cur = getStudentName();
    if(cur) map[cur] = true;
    var db = readJson(ATTENDANCE_DB_KEY, {});
    Object.keys(db).forEach(function(dt){
      Object.keys(db[dt] || {}).forEach(function(st){ map[st] = true; });
    });
    return Object.keys(map);
  }

  function renderTeacherPortal(){
    var body = document.getElementById("spTeacherModalBody");
    if(!body) return;
    var reqs = readJson(TEACHER_REQ_KEY, {});
    var activeId = localStorage.getItem(TEACHER_ACTIVE_KEY) || "";
    var activeObj = reqs[activeId] || null;
    var list = Object.values(reqs);
    var out = "";

    if(activeObj && activeObj.status === "approved"){
      var today = getTodayKey();
      var db = readJson(ATTENDANCE_DB_KEY, {});
      var dayMap = db[today] || {};
      var roster = getRoster();

      out += '<div class="gz-t-panel">' +
        '<div style="font-size:13px;font-weight:800;color:#4ade80;">Approved Teacher Session: ' + escapeHtml(activeObj.name) + '</div>' +
        '<div style="font-size:11px;color:#94a3b8;margin-top:2px;">Date: ' + today + '</div>' +
        '<div style="display:flex;gap:6px;margin-top:10px;">' +
          '<input id="gzAddStudentInp" class="gz-t-input" style="margin:0;" type="text" placeholder="Student name..." />' +
          '<button type="button" class="gz-t-btn cyan" style="margin:0;white-space:nowrap;" onclick="sparkAddAttendanceStudent()">+ Add</button>' +
        '</div>' +
      '</div>';

      out += '<div class="gz-t-panel">';
      roster.forEach(function(st){
        var mark = dayMap[st] || "-";
        out += '<div class="gz-roll-row">' +
          '<b>' + escapeHtml(st) + '</b>' +
          '<div>' +
            '<button type="button" class="gz-t-btn ' + (mark === "P" ? "green" : "ghost") + '" style="margin:0 4px 0 0;padding:6px 10px;" onclick="sparkMarkAttendanceRow(\'' + escapeJs(st) + '\', \'P\')">Present</button>' +
            '<button type="button" class="gz-t-btn ' + (mark === "A" ? "red" : "ghost") + '" style="margin:0;padding:6px 10px;" onclick="sparkMarkAttendanceRow(\'' + escapeJs(st) + '\', \'A\')">Absent</button>' +
          '</div>' +
        '</div>';
      });
      out += '</div>';
    } else {
      out += '<div class="gz-t-panel">' +
        '<div style="font-size:13px;font-weight:800;color:#ffffff;">Teacher Request</div>' +
        '<input id="gzTeacherNameInp" class="gz-t-input" type="text" placeholder="Teacher Name" value="' + (activeObj ? escapeHtml(activeObj.name) : "") + '" />' +
        '<button type="button" class="gz-t-btn cyan" onclick="sparkSubmitTeacherRequest()">Request Access</button>' +
        (activeObj ? '<div style="margin-top:6px;font-size:11px;font-weight:800;color:#fbbf24;">Status: ' + activeObj.status.toUpperCase() + '</div>' : '') +
      '</div>';
    }

    // Direct Admin PIN Submit box inside Teacher Portal
    out += '<div class="gz-t-panel">' +
      '<div style="font-size:13px;font-weight:800;color:#fbbf24;">Admin Approval Submit</div>' +
      '<input id="gzAdminPinInp" class="gz-t-input" type="password" placeholder="Enter Admin PIN (0707)" />' +
      '<button type="button" class="gz-t-btn green" onclick="sparkAdminSubmitApproval(\'' + escapeJs(activeId) + '\')">Submit & Approve</button>';

    if(list.length > 0){
      out += '<div style="margin-top:10px;border-top:1px solid rgba(148,163,184,0.16);padding-top:8px;">';
      list.forEach(function(r){
        out += '<div class="gz-roll-row">' +
          '<div><b>' + escapeHtml(r.name) + '</b> <span style="color:#94a3b8;">(' + r.status + ')</span></div>' +
          '<div>' +
            '<button type="button" class="gz-t-btn green" style="margin:0 4px 0 0;padding:5px 9px;" onclick="sparkAdminSubmitApproval(\'' + escapeJs(r.id) + '\')">Approve</button>' +
            '<button type="button" class="gz-t-btn red" style="margin:0;padding:5px 9px;" onclick="sparkAdminRejectTeacher(\'' + escapeJs(r.id) + '\')">Reject</button>' +
          '</div>' +
        '</div>';
      });
      out += '</div>';
    }
    out += '</div>';

    body.innerHTML = out;
  }

  function escapeHtml(s){
    return String(s || "").replace(/[&<>"']/g, function(m){
      return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m];
    });
  }
  function escapeJs(s){
    return String(s || "").replace(/\\/g, "\\\\").replace(/'/g, "\\'");
  }

  mountBottomRightSoundPill();
  setInterval(mountBottomRightSoundPill, 1200);
})();
</script>
<!-- SPARK_GENZ_UPGRADE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", genz_upgrade + "\n</body>", 1)
else:
    html = html + genz_upgrade

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Upgrade Teacher Portal admin submit, Gen-Z pro profile drawer, and soft SFX placement" && git push')
print("🎧 GEN-Z PRO PROFILE, TEACHER SUBMIT & SOFT SFX PUSHED! v=", ver)
