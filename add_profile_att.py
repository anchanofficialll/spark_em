import base64, json, os, re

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
.sp-modal{position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.65);display:none;align-items:center;justify-content:center;padding:12px;font-family:system-ui,-apple-system,sans-serif}
.sp-box{background:#fff;color:#111827;width:100%;max-width:440px;max-height:88vh;border-radius:16px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 15px 40px rgba(0,0,0,.35)}
.sp-hdr{color:#fff;padding:14px 16px;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:16px}
.sp-hdr-blue{background:#2563eb}
.sp-hdr-green{background:#16a34a}
.sp-close{background:rgba(255,255,255,.2);border:none;color:#fff;width:30px;height:30px;border-radius:50%;font-size:18px;cursor:pointer}
.sp-body{padding:14px;overflow-y:auto;flex:1}
.sp-card{background:#f8fafc;border:1px solid #e2e8f0;border-radius:12px;padding:12px;margin-bottom:12px}
.sp-row{display:flex;gap:8px;margin-bottom:10px;align-items:center}
.sp-inp{flex:1;padding:10px;border:1px solid #d1d5db;border-radius:10px;font-size:14px;outline:none;width:100%;box-sizing:border-box}
.sp-btn{padding:10px 14px;border:none;border-radius:10px;font-weight:700;font-size:13px;cursor:pointer}
.sp-green{background:#16a34a;color:#fff}
.sp-blue{background:#2563eb;color:#fff}
.sp-dark{background:#111827;color:#fff}
.sp-gray{background:#f3f4f6;color:#111827}
.sp-badge{display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;font-weight:700}
.b-stu{background:#e0f2fe;color:#0369a1}
.b-mam{background:#dcfce7;color:#15803d}
.b-adm{background:#fef3c7;color:#b45309}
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

<div class="sp-dock">
  <button class="sp-fab sp-fab-prof" onclick="openProfileModal()">👤 Profile</button>
  <button class="sp-fab sp-fab-att" onclick="openAttModal()">📋 Attendance</button>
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
        <div style="font-size:36px;margin-bottom:4px;">👤</div>
        <div id="profNameDisp" style="font-size:18px;font-weight:800;margin-bottom:4px;">Student</div>
        <div id="profBadge" class="sp-badge b-stu">🎓 Student</div>
        <div style="margin-top:10px;font-size:13px;color:#475569;">
          Your ID: <strong id="profIdDisp" style="color:#111827;font-size:15px;">EM-0000</strong>
          <button class="sp-btn sp-gray" style="padding:4px 8px;margin-left:6px;font-size:12px;" onclick="copyMyId()">Copy</button>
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
        <div style="font-weight:700;font-size:13px;margin-bottom:4px;">👩‍🏫 Are you a Ma'am / Teacher?</div>
        <div style="font-size:12px;color:#64748b;margin-bottom:8px;">Send your ID to Admin, get your 6-digit Verify Code, and enter it below.</div>
        <div class="sp-row" style="margin-bottom:0;">
          <input id="mamCodeInp" type="text" inputmode="numeric" maxlength="6" class="sp-inp" placeholder="6-digit Verify Code">
          <button class="sp-btn sp-green" onclick="verifyAsMam()">Verify</button>
        </div>
        <div id="mamVerifyMsg" style="font-size:12px;font-weight:700;margin-top:6px;"></div>
      </div>

      <div class="sp-card" style="background:#fffbeb;border-color:#fde68a;">
        <div style="font-weight:700;font-size:13px;margin-bottom:6px;color:#92400e;">👑 Admin Verification Panel</div>
        <div id="admLockView" class="sp-row" style="margin-bottom:0;">
          <input id="admPinInp" type="password" inputmode="numeric" class="sp-inp" placeholder="Admin PIN">
          <button class="sp-btn sp-dark" onclick="unlockAdminPanel()">Unlock</button>
        </div>
        <div id="admOpenView" style="display:none;">
          <div style="font-size:12px;color:#92400e;margin-bottom:6px;">Enter Ma'am's ID to generate her Verify Code:</div>
          <div class="sp-row">
            <input id="admTargetId" type="text" class="sp-inp" placeholder="e.g. EM-4821">
            <button class="sp-btn sp-dark" onclick="genMamCode()">Generate</button>
          </div>
          <div id="admCodeOut" style="font-size:14px;font-weight:800;color:#15803d;text-align:center;"></div>
        </div>
      </div>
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

    <div id="attLockedView" class="sp-body" style="text-align:center;padding:28px 16px;">
      <div style="font-size:36px;margin-bottom:8px;">🔒</div>
      <div style="font-size:16px;font-weight:800;margin-bottom:6px;">Teacher / Admin Only</div>
      <div style="font-size:13px;color:#64748b;margin-bottom:16px;">Open <b>👤 Profile</b>, send your ID to Admin, and verify as Ma'am to unlock Attendance.</div>
      <button class="sp-btn sp-blue" onclick="closeAttModal();openProfileModal();">Go to Profile</button>
    </div>

    <div id="attMainView" style="display:none;flex-direction:column;flex:1;overflow:hidden;">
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
  var ADMIN_PIN = "0707";
  var K_ID = "spark_user_uid_v1";
  var K_NAME = "spark_user_name_v1";
  var K_ROLE = "spark_user_role_v1"; // student | mam | admin
  var K_STU = "spark_att_students_v1";
  var K_REC = "spark_att_records_v1";

  function getUid(){
    var id = localStorage.getItem(K_ID);
    if(!id){
      id = "EM-" + (Math.floor(1000 + Math.random() * 9000));
      localStorage.setItem(K_ID, id);
    }
    return id;
  }

  function makeVerifyCode(id){
    var s = id.trim().toUpperCase() + "_SPARK_MAM_2026";
    var h = 0;
    for(var i=0;i<s.length;i++) h = ((h << 5) - h + s.charCodeAt(i)) | 0;
    return String(Math.abs(h) % 900000 + 100000);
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

  function refreshProfileUI(){
    var uid = getUid();
    var role = getRole();
    var name = getName();
    document.getElementById("profIdDisp").textContent = uid;
    document.getElementById("profNameDisp").textContent = name;
    document.getElementById("profNameInp").value = name;
    var badge = document.getElementById("profBadge");
    if(role === "admin"){
      badge.className = "sp-badge b-adm";
      badge.textContent = "👑 Admin";
      document.getElementById("mamVerifyBox").style.display = "none";
      document.getElementById("admLockView").style.display = "none";
      document.getElementById("admOpenView").style.display = "block";
    }else if(role === "mam"){
      badge.className = "sp-badge b-mam";
      badge.textContent = "✅ Verified Ma'am";
      document.getElementById("mamVerifyBox").style.display = "none";
    }else{
      badge.className = "sp-badge b-stu";
      badge.textContent = "🎓 Student";
      document.getElementById("mamVerifyBox").style.display = "block";
    }
  }

  window.openProfileModal = function(){
    refreshProfileUI();
    document.getElementById("profModal").style.display = "flex";
  };
  window.closeProfileModal = function(){
    document.getElementById("profModal").style.display = "none";
  };
  window.copyMyId = function(){
    var id = getUid();
    if(navigator.clipboard) navigator.clipboard.writeText(id).then(function(){ alert("ID Copied: " + id); });
    else prompt("Copy your ID:", id);
  };
  window.saveProfileName = function(){
    var n = document.getElementById("profNameInp").value.trim();
    if(!n) return;
    localStorage.setItem(K_NAME, n);
    refreshProfileUI();
  };
  window.verifyAsMam = function(){
    var code = document.getElementById("mamCodeInp").value.trim();
    var expected = makeVerifyCode(getUid());
    var msg = document.getElementById("mamVerifyMsg");
    if(code === expected){
      localStorage.setItem(K_ROLE, "mam");
      msg.style.color = "#15803d";
      msg.textContent = "Verified as Ma'am!";
      refreshProfileUI();
    }else{
      msg.style.color = "#dc2626";
      msg.textContent = "Invalid Code! Ask Admin for your ID's code.";
    }
  };
  window.unlockAdminPanel = function(){
    var pin = document.getElementById("admPinInp").value.trim();
    if(pin === ADMIN_PIN){
      localStorage.setItem(K_ROLE, "admin");
      refreshProfileUI();
    }else{
      alert("Wrong Admin PIN!");
    }
  };
  window.genMamCode = function(){
    var tid = document.getElementById("admTargetId").value.trim().toUpperCase();
    if(!tid) return;
    var code = makeVerifyCode(tid);
    document.getElementById("admCodeOut").innerHTML = "Verify Code for " + tid + ": <span style='font-size:18px;letter-spacing:2px;'>" + code + "</span>";
  };

  window.openAttModal = function(){
    document.getElementById("attModal").style.display = "flex";
    if(!document.getElementById("attDate").value) document.getElementById("attDate").value = todayStr();
    var role = getRole();
    if(role === "mam" || role === "admin"){
      document.getElementById("attLockedView").style.display = "none";
      document.getElementById("attMainView").style.display = "flex";
      renderAttList();
    }else{
      document.getElementById("attLockedView").style.display = "block";
      document.getElementById("attMainView").style.display = "none";
    }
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

html = html.replace("</body>", widget + "\n</body>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Profile page and Admin Teacher Verification" && git push')
print("PROFILE + ADMIN VERIFY + ATTENDANCE PUSHED!")
