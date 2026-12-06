import base64, json, os, re

# Auto-read Telegram Token & Chat ID
TG_BOT_TOKEN, TG_CHAT_ID = "", ""
for fn in ["update_spark_tg.py", "make_tg_verify.py", "add_onboard_sound.py", "index.html"]:
    if os.path.exists(fn):
        txt = open(fn, "r", encoding="utf-8").read()
        tm = re.search(r'(?:TG_BOT_TOKEN|TG_TOKEN)\s*=\s*"([^"]+)"', txt)
        cm = re.search(r'TG_CHAT_ID\s*=\s*"([^"]+)"', txt)
        if tm and "YOUR_" not in tm.group(1) and tm.group(1).strip(): TG_BOT_TOKEN = tm.group(1).strip()
        if cm and "YOUR_" not in cm.group(1) and cm.group(1).strip(): TG_CHAT_ID = cm.group(1).strip()

if not TG_BOT_TOKEN or not TG_CHAT_ID:
    TG_BOT_TOKEN = input("Enter TG_BOT_TOKEN: ").strip()
    TG_CHAT_ID = input("Enter TG_CHAT_ID: ").strip()

src_file = "index_default_backup.html" if os.path.exists("index_default_backup.html") else "index.html"
with open(src_file, "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_ATT_START -->.*?<!-- SPARK_ATT_END -->', '', html, flags=re.S)

widget = r"""
<!-- SPARK_ATT_START -->
<style>
.sp-dock{position:fixed;right:14px;bottom:16px;z-index:9990;display:flex;gap:8px}
.sp-fab{border:none;border-radius:999px;padding:10px 14px;font-weight:700;font-size:13px;box-shadow:0 6px 18px rgba(0,0,0,.28);cursor:pointer;display:flex;align-items:center;gap:5px;color:#fff}
.sp-fab-prof{background:#2563eb}
.sp-fab-att{background:#16a34a}
.sp-modal{position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.72);display:none;align-items:center;justify-content:center;padding:14px;font-family:system-ui,-apple-system,sans-serif}
.sp-box{background:#fff;color:#111827;width:100%;max-width:440px;max-height:88vh;border-radius:16px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 15px 40px rgba(0,0,0,.35)}
.sp-hdr{color:#fff;padding:14px 16px;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:16px}
.sp-hdr-blue{background:#2563eb}
.sp-hdr-green{background:#16a34a}
.sp-close{background:rgba(255,255,255,.2);border:none;color:#fff;width:30px;height:30px;border-radius:50%;font-size:18px;cursor:pointer}
.sp-body{padding:14px;overflow-y:auto;flex:1}
.sp-card{background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:12px;margin-bottom:12px}
.sp-row{display:flex;gap:8px;margin-bottom:10px;align-items:center}
.sp-inp{flex:1;padding:11px;border:1px solid #d1d5db;border-radius:10px;font-size:14px;outline:none;width:100%;box-sizing:border-box}
.sp-btn{padding:11px 14px;border:none;border-radius:10px;font-weight:700;font-size:13px;cursor:pointer}
.sp-green{background:#16a34a;color:#fff}
.sp-blue{background:#2563eb;color:#fff}
.sp-gray{background:#f3f4f6;color:#111827}
.sp-badge{display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:700}
.b-stu{background:#e0f2fe;color:#0369a1}
.b-mam{background:#dcfce7;color:#15803d}
.b-pend{background:#fef3c7;color:#b45309}
.ob-roles{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0 14px}
.ob-role{border:2px solid #e2e8f0;border-radius:12px;padding:14px 10px;text-align:center;cursor:pointer;background:#f8fafc}
.ob-role.active{border-color:#16a34a;background:#f0fdf4}
.ob-role-ico{font-size:28px;margin-bottom:4px}
.ob-role-txt{font-weight:800;font-size:14px;color:#111827}
.att-stats{display:flex;justify-content:space-between;background:#f0fdf4;border:1px solid #bbf7d0;padding:8px 12px;border-radius:10px;font-size:13px;font-weight:700;margin-bottom:10px;color:#166534}
.att-item{display:flex;align-items:center;justify-content:space-between;padding:9px 10px;border:1px solid #e5e7eb;border-radius:10px;margin-bottom:7px;background:#fff}
.att-name{font-weight:600;font-size:14px;flex:1;padding-right:8px}
.att-pa{display:flex;gap:6px;align-items:center}
.pa-btn{width:36px;height:34px;border-radius:8px;border:1px solid #d1d5db;background:#f9fafb;font-weight:800;cursor:pointer;font-size:13px}
.pa-btn.p-on{background:#16a34a;color:#fff;border-color:#16a34a}
.pa-btn.a-on{background:#dc2626;color:#fff;border-color:#dc2626}
.att-del{background:none;border:none;color:#9ca3af;font-size:16px;cursor:pointer;padding:0 4px}
.sp-ftr{padding:12px 14px;border-top:1px solid #e5e7eb;display:flex;gap:8px;background:#f9fafb}
</style>

<!-- FIRST-TIME WELCOME / ROLE MODAL -->
<div id="obModal" class="sp-modal" style="z-index:10050;">
  <div class="sp-box" style="max-width:380px;">
    <div class="sp-hdr sp-hdr-green" style="justify-content:center;">
      <span>⚡ Welcome to SPARK EM</span>
    </div>
    <div class="sp-body">
      <div style="font-size:13px;font-weight:700;color:#374151;margin-bottom:6px;">Enter Your Name</div>
      <input id="obNameInp" type="text" class="sp-inp" placeholder="Your full name">
      <div style="font-size:13px;font-weight:700;color:#374151;margin-top:14px;">Select Your Role</div>
      <div class="ob-roles">
        <div id="obRoleStu" class="ob-role active" onclick="pickObRole('student')">
          <div class="ob-role-ico">🎓</div>
          <div class="ob-role-txt">Student</div>
        </div>
        <div id="obRoleMam" class="ob-role" onclick="pickObRole('teacher')">
          <div class="ob-role-ico">👩‍🏫</div>
          <div class="ob-role-txt">Teacher</div>
        </div>
      </div>
      <button class="sp-btn sp-green" style="width:100%;font-size:15px;" onclick="finishOnboarding()">Continue →</button>
      <div id="obErr" style="color:#dc2626;font-size:12px;font-weight:700;text-align:center;margin-top:8px;"></div>
    </div>
  </div>
</div>

<div class="sp-dock">
  <button class="sp-fab sp-fab-prof" onclick="openProfileModal()">👤 Profile</button>
  <button id="attFabBtn" class="sp-fab sp-fab-att" style="display:none;" onclick="openAttModal()">📋 Attendance</button>
</div>

<!-- PROFILE MODAL -->
<div id="profModal" class="sp-modal">
  <div class="sp-box">
    <div class="sp-hdr sp-hdr-blue">
      <span>👤 My Profile</span>
      <button class="sp-close" onclick="closeProfileModal()">×</button>
    </div>
    <div class="sp-body">
      <div class="sp-card" style="text-align:center;">
        <div style="font-size:38px;margin-bottom:4px;">👤</div>
        <div id="profNameDisp" style="font-size:18px;font-weight:800;margin-bottom:4px;">Student</div>
        <div id="profBadge" class="sp-badge b-stu">🎓 Student</div>
        <div style="margin-top:10px;font-size:13px;color:#475569;">
          ID: <strong id="profIdDisp" style="color:#111827;font-size:15px;">EM-0000</strong>
        </div>
      </div>

      <div class="sp-card">
        <div style="font-weight:700;font-size:13px;margin-bottom:6px;">Update Name</div>
        <div class="sp-row" style="margin-bottom:0;">
          <input id="profNameInp" type="text" class="sp-inp" placeholder="Enter your name">
          <button class="sp-btn sp-blue" onclick="saveProfileName()">Save</button>
        </div>
      </div>

      <div id="mamVerifyBox" class="sp-card">
        <div style="font-weight:700;font-size:13px;margin-bottom:4px;">👩‍🏫 Teacher / Ma'am Verification</div>
        <div style="font-size:12px;color:#64748b;margin-bottom:10px;">Tap Request Access. Once Admin pins your ID in Telegram, tap Check Status.</div>
        <div class="sp-row" style="margin-bottom:0;">
          <button class="sp-btn sp-green" style="flex:1;" onclick="reqTeacherAccess()">📩 Request Access</button>
          <button class="sp-btn sp-blue" style="flex:1;" onclick="checkTgApproval(true)">🔄 Check Status</button>
        </div>
        <div id="mamVerifyMsg" style="font-size:12px;font-weight:700;margin-top:8px;text-align:center;"></div>
      </div>

      <button id="spLogoutBtn" class="sp-btn" style="width:100%;background:#fee2e2;color:#dc2626;margin-top:4px;" onclick="sparkLogout()">🚪 Logout / Switch Role</button>
    </div>
  </div>
</div>

<!-- ATTENDANCE MODAL -->
<div id="attModal" class="sp-modal">
  <div class="sp-box">
    <div class="sp-hdr sp-hdr-green">
      <span>📋 Class Attendance</span>
      <button class="sp-close" onclick="closeAttModal()">×</button>
    </div>
    <div style="display:flex;flex-direction:column;flex:1;overflow:hidden;">
      <div class="sp-body">
        <div class="sp-row">
          <input id="attDate" type="date" class="sp-inp" onchange="renderAttList()">
          <button class="sp-btn sp-green" onclick="markAllPresent()">All P</button>
        </div>
        <div class="att-stats" id="attStats">Total: 0 | P: 0 | A: 0</div>
        <div class="sp-row">
          <input id="attNewStudent" type="text" class="sp-inp" placeholder="Add student name (or a, b, c)">
          <button class="sp-btn sp-blue" onclick="addAttStudent()">+ Add</button>
        </div>
        <div id="attList"></div>
      </div>
      <div class="sp-ftr">
        <button class="sp-btn sp-green" style="flex:1;" onclick="shareAttWA()">📤 WhatsApp</button>
        <button class="sp-btn sp-gray" style="flex:1;" onclick="copyAttReport()">📋 Copy</button>
      </div>
    </div>
  </div>
</div>

<script>
(function(){
  var TG_TOKEN = "__TG_BOT_TOKEN__";
  var TG_CHAT_ID = "__TG_CHAT_ID__";

  var K_ID = "spark_user_uid_v1";
  var K_NAME = "spark_user_name_v1";
  var K_ROLE = "spark_user_role_v1";
  var K_DONE = "spark_onboarded_v2";
  var K_STU = "spark_att_students_v1";
  var K_REC = "spark_att_records_v1";
  var selectedObRole = "student";

  function playDecentChime(){
    try{
      var AC = window.AudioContext || window.webkitAudioContext;
      if(!AC) return;
      var ctx = new AC();
      var osc = ctx.createOscillator();
      var gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(587.33, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(880, ctx.currentTime + 0.14);
      gain.gain.setValueAtTime(0.08, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.35);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.36);
    }catch(e){}
  }

  var origAudioPlay = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function(){
    var role = localStorage.getItem(K_ROLE) || "student";
    if(role === "mam" || role === "pending_mam"){
      playDecentChime();
      return Promise.resolve();
    }
    return origAudioPlay.apply(this, arguments);
  };

  function sendTg(msg){
    if(!TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    var url = "https://api.telegram.org/bot" + TG_TOKEN + "/sendMessage?chat_id=" + encodeURIComponent(TG_CHAT_ID) + "&text=" + encodeURIComponent(msg);
    try { fetch(url).catch(function(){ var i = new Image(); i.src = url; }); }
    catch(e) { var i = new Image(); i.src = url; }
  }

  function getUid(){
    var id = localStorage.getItem(K_ID);
    if(!id){
      id = "EM-" + (Math.floor(1000 + Math.random() * 9000));
      localStorage.setItem(K_ID, id);
    }
    return id;
  }

  function getRole(){ return localStorage.getItem(K_ROLE) || "student"; }
  function getName(){ return localStorage.getItem(K_NAME) || "Student"; }
  function getStu(){ try{ return JSON.parse(localStorage.getItem(K_STU) || "[]"); }catch(e){ return []; } }
  function saveStu(a){ localStorage.setItem(K_STU, JSON.stringify(a)); }
  function getRec(){ try{ return JSON.parse(localStorage.getItem(K_REC) || "{}"); }catch(e){ return {}; } }
  function saveRec(r){ localStorage.setItem(K_REC, JSON.stringify(r)); }

  function todayStr(){
    var d = new Date();
    return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,'0')+"-"+String(d.getDate()).padStart(2,'0');
  }

  function refreshUI(){
    var uid = getUid();
    var role = getRole();
    var name = getName();
    document.getElementById("profIdDisp").textContent = uid;
    document.getElementById("profNameDisp").textContent = name;
    document.getElementById("profNameInp").value = name;
    var badge = document.getElementById("profBadge");
    if(role === "mam"){
      badge.className = "sp-badge b-mam";
      badge.textContent = "✅ Verified Teacher";
      document.getElementById("mamVerifyBox").style.display = "none";
      document.getElementById("attFabBtn").style.display = "flex";
    }else if(role === "pending_mam"){
      badge.className = "sp-badge b-pend";
      badge.textContent = "⏳ Teacher (Pending)";
      document.getElementById("mamVerifyBox").style.display = "block";
      document.getElementById("attFabBtn").style.display = "none";
    }else{
      badge.className = "sp-badge b-stu";
      badge.textContent = "🎓 Student";
      document.getElementById("mamVerifyBox").style.display = "block";
      document.getElementById("attFabBtn").style.display = "none";
    }
  }

  window.pickObRole = function(r){
    selectedObRole = r;
    document.getElementById("obRoleStu").classList.toggle("active", r === "student");
    document.getElementById("obRoleMam").classList.toggle("active", r === "teacher");
    if(r === "teacher") playDecentChime();
  };

  window.finishOnboarding = function(){
    var name = document.getElementById("obNameInp").value.trim();
    if(!name){
      document.getElementById("obErr").textContent = "Please enter your name!";
      return;
    }
    localStorage.setItem(K_NAME, name);
    localStorage.setItem(K_DONE, "1");
    var uid = getUid();
    if(selectedObRole === "teacher"){
      localStorage.setItem(K_ROLE, "pending_mam");
      playDecentChime();
      sendTg("🔔 Teacher Verification Request!\n👤 Name: " + name + "\n🆔 ID: " + uid + "\n\n👉 Approve madoke ee ID na chat alli PIN madu: " + uid);
    }else{
      localStorage.setItem(K_ROLE, "student");
      sendTg("⚡ New Student Joined\n👤 Name: " + name + "\n🆔 ID: " + uid);
    }
    document.getElementById("obModal").style.display = "none";
    refreshUI();
  };

  window.sparkLogout = function(){
    localStorage.removeItem(K_DONE);
    localStorage.removeItem(K_ROLE);
    sessionStorage.removeItem("spark_tg_sent");
    document.getElementById("profModal").style.display = "none";
    document.getElementById("attFabBtn").style.display = "none";
    document.getElementById("obNameInp").value = getName() === "Student" ? "" : getName();
    document.getElementById("obErr").textContent = "";
    pickObRole("student");
    document.getElementById("obModal").style.display = "flex";
  };

  window.checkTgApproval = function(showMsg){
    if(!TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    var msgEl = document.getElementById("mamVerifyMsg");
    if(showMsg && msgEl){ msgEl.style.color = "#2563eb"; msgEl.textContent = "Checking with Admin..."; }

    fetch("https://api.telegram.org/bot" + TG_TOKEN + "/getChat?chat_id=" + encodeURIComponent(TG_CHAT_ID))
      .then(function(r){ return r.json(); })
      .then(function(data){
        var pinned = (data && data.result && data.result.pinned_message && data.result.pinned_message.text) ? data.result.pinned_message.text : "";
        var myId = getUid().toUpperCase();
        if(pinned.toUpperCase().indexOf(myId) !== -1){
          if(getRole() !== "mam"){
            localStorage.setItem(K_ROLE, "mam");
            refreshUI();
            playDecentChime();
            sendTg("✅ Teacher Unlocked!\n👤 Name: " + getName() + "\n🆔 ID: " + myId);
          }
          if(showMsg && msgEl){ msgEl.style.color = "#15803d"; msgEl.textContent = "✅ Approved! Attendance Unlocked."; }
        }else{
          if(showMsg && msgEl){ msgEl.style.color = "#d97706"; msgEl.textContent = "⏳ Pending Admin approval in Telegram."; }
        }
      })
      .catch(function(){
        if(showMsg && msgEl){ msgEl.style.color = "#dc2626"; msgEl.textContent = "Check internet connection."; }
      });
  };

  window.reqTeacherAccess = function(){
    localStorage.setItem(K_ROLE, "pending_mam");
    playDecentChime();
    refreshUI();
    var msgEl = document.getElementById("mamVerifyMsg");
    sendTg("🔔 Teacher Verification Request!\n👤 Name: " + getName() + "\n🆔 ID: " + getUid() + "\n\n👉 Approve madoke ee ID na chat alli PIN madu: " + getUid());
    if(msgEl){
      msgEl.style.color = "#15803d";
      msgEl.textContent = "📩 Request sent to Admin! Wait for approval.";
    }
  };

  if(!localStorage.getItem(K_DONE)){
    document.getElementById("obModal").style.display = "flex";
  }else if(!sessionStorage.getItem("spark_tg_sent")){
    sessionStorage.setItem("spark_tg_sent", "1");
    sendTg("⚡ SPARK EM Login\n👤 Name: " + getName() + "\n🆔 ID: " + getUid() + "\n🏷️ Role: " + getRole());
  }

  refreshUI();
  if(getRole() !== "mam") checkTgApproval(false);

  window.openProfileModal = function(){ refreshUI(); document.getElementById("profModal").style.display = "flex"; };
  window.closeProfileModal = function(){ document.getElementById("profModal").style.display = "none"; };

  window.saveProfileName = function(){
    var n = document.getElementById("profNameInp").value.trim();
    if(!n) return;
    localStorage.setItem(K_NAME, n);
    refreshUI();
    sendTg("✏️ Profile Updated\n👤 Name: " + n + "\n🆔 ID: " + getUid());
    alert("Name saved!");
  };

  window.openAttModal = function(){
    if(getRole() !== "mam") return;
    playDecentChime();
    document.getElementById("attModal").style.display = "flex";
    if(!document.getElementById("attDate").value) document.getElementById("attDate").value = todayStr();
    renderAttList();
  };
  window.closeAttModal = function(){ document.getElementById("attModal").style.display = "none"; };

  window.addAttStudent = function(){
    var inp = document.getElementById("attNewStudent");
    var raw = inp.value.trim();
    if(!raw) return;
    var list = getStu();
    raw.split(",").forEach(function(n){
      n = n.trim();
      if(n && list.indexOf(n) === -1) list.push(n);
    });
    saveStu(list);
    inp.value = "";
    renderAttList();
  };
  window.delAttStudent = function(name){
    if(!confirm("Remove " + name + "?")) return;
    saveStu(getStu().filter(function(x){ return x !== name; }));
    renderAttList();
  };
  window.setAttStatus = function(name, st){
    var dt = document.getElementById("attDate").value || todayStr();
    var rec = getRec();
    if(!rec[dt]) rec[dt] = {};
    rec[dt][name] = st;
    saveRec(rec);
    renderAttList();
  };
  window.markAllPresent = function(){
    var dt = document.getElementById("attDate").value || todayStr();
    var rec = getRec();
    if(!rec[dt]) rec[dt] = {};
    getStu().forEach(function(n){ rec[dt][n] = "P"; });
    saveRec(rec);
    renderAttList();
  };
  window.renderAttList = function(){
    var dt = document.getElementById("attDate").value || todayStr();
    var stu = getStu();
    var dayRec = getRec()[dt] || {};
    var box = document.getElementById("attList");
    var p = 0, a = 0;
    if(stu.length === 0){
      box.innerHTML = '<div style="text-align:center;color:#6b7280;padding:24px 10px;font-size:14px;">No students added yet.<br>Type a name above and tap + Add.</div>';
      document.getElementById("attStats").textContent = "Total: 0 | P: 0 | A: 0";
      return;
    }
    var out = "";
    stu.forEach(function(name, idx){
      var st = dayRec[name] || "";
      if(st === "P") p++;
      if(st === "A") a++;
      var safe = name.replace(/'/g, "\\'");
      out += '<div class="att-item">'
        + '<div class="att-name">' + (idx+1) + '. ' + name + '</div>'
        + '<div class="att-pa">'
        + '<button class="pa-btn ' + (st==="P"?"p-on":"") + '" onclick="setAttStatus(\''+safe+'\',\'P\')">P</button>'
        + '<button class="pa-btn ' + (st==="A"?"a-on":"") + '" onclick="setAttStatus(\''+safe+'\',\'A\')">A</button>'
        + '<button class="att-del" onclick="delAttStudent(\''+safe+'\')">×</button>'
        + '</div></div>';
    });
    box.innerHTML = out;
    document.getElementById("attStats").textContent = "Total: " + stu.length + " | Present: " + p + " | Absent: " + a;
  };
  function buildReport(){
    var dt = document.getElementById("attDate").value || todayStr();
    var stu = getStu();
    var dayRec = getRec()[dt] || {};
    var pList = [], aList = [];
    stu.forEach(function(n){
      if(dayRec[n] === "P") pList.push(n);
      else if(dayRec[n] === "A") aList.push(n);
    });
    var txt = "*ITI EM Attendance Report*\nDate: " + dt + "\nTotal: " + stu.length + " | Present: " + pList.length + " | Absent: " + aList.length;
    if(aList.length > 0) txt += "\n\n*Absent Students:*\n" + aList.map(function(n,i){ return (i+1)+". "+n; }).join("\n");
    else if(stu.length > 0) txt += "\n\nAll students present!";
    return txt;
  }
  window.shareAttWA = function(){ window.open("https://wa.me/?text=" + encodeURIComponent(buildReport()), "_blank"); };
  window.copyAttReport = function(){
    var txt = buildReport();
    if(navigator.clipboard) navigator.clipboard.writeText(txt).then(function(){ alert("Report copied!"); });
    else prompt("Copy report:", txt);
  };
})();
</script>
<!-- SPARK_ATT_END -->
"""

widget = widget.replace("__TG_BOT_TOKEN__", TG_BOT_TOKEN).replace("__TG_CHAT_ID__", TG_CHAT_ID)
html = html.replace("</body>", widget + "\n</body>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix Profile JS syntax error + clean Logout" && git push')
print("✅ CLEAN PROFILE + LOGOUT PUSHED!")
