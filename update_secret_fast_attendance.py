import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_SHASHIKALA_UI_START -->.*?<!-- SPARK_SHASHIKALA_UI_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_ABSENT_IMG_WA_START -->.*?<!-- SPARK_ABSENT_IMG_WA_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_LEADERBOARD_FAST_ATT_START -->.*?<!-- SPARK_LEADERBOARD_FAST_ATT_END -->', '', html, flags=re.S)

secret_att_block = r"""
<!-- SPARK_SECRET_FAST_ATT_START -->
<style id="sparkSecretFastAttCss">
  #sparkFastAttBtn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 9px 14px;
    border-radius: 12px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: #1e293b;
    color: #f8fafc;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  }
  #sparkSecretModalBg {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 99999;
    background: rgba(15, 23, 42, 0.8);
    align-items: center;
    justify-content: center;
    padding: 12px;
  }
  #sparkSecretModalBg.open {
    display: flex !important;
  }
  #sparkSecretCard {
    width: 100%;
    max-width: 460px;
    max-height: 88vh;
    overflow-y: auto;
    background: #fcfbf8;
    color: #0f172a;
    border-radius: 18px;
    padding: 16px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 24px 54px rgba(0, 0, 0, 0.42);
    font-family: inherit;
  }
  .spark-sec-tabs {
    display: flex;
    gap: 6px;
    margin-bottom: 12px;
  }
  .spark-sec-tabs button {
    flex: 1;
    padding: 8px 10px;
    border-radius: 10px;
    border: 1px solid #cbd5e1;
    background: #f1f5f9;
    color: #0f172a;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
  }
  .spark-sec-tabs button.active {
    background: #0f172a;
    color: #ffffff;
    border-color: #0f172a;
  }
  .spark-sec-input {
    width: 100%;
    box-sizing: border-box;
    padding: 10px 12px;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    font-size: 13.5px;
    background: #ffffff;
    color: #0f172a;
    margin-bottom: 8px;
  }
  .spark-sec-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 10px;
  }
  .spark-sec-stat-box {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 8px;
    text-align: center;
  }
  .spark-sec-stat-num {
    font-size: 16px;
    font-weight: 800;
    line-height: 1.1;
  }
  .spark-sec-stat-lbl {
    font-size: 11px;
    color: #64748b;
    margin-top: 2px;
    font-weight: 600;
  }
  .spark-sec-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 9px 11px;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    margin-bottom: 8px;
    background: #ffffff;
  }
  .spark-sec-row.is-absent {
    background: #fff5f5;
    border-color: #fecaca;
  }
  .spark-sec-row.is-present {
    background: #f0fdf4;
    border-color: #bbf7d0;
  }
  .spark-sec-name {
    font-size: 13.5px;
    font-weight: 700;
    color: #0f172a;
  }
  .spark-sec-tag {
    font-size: 11px;
    font-weight: 700;
    margin-top: 2px;
    color: #64748b;
  }
  .spark-sec-row.is-absent .spark-sec-tag {
    color: #dc2626;
  }
  .spark-sec-row.is-present .spark-sec-tag {
    color: #15803d;
  }
  .spark-sec-actions {
    display: flex;
    gap: 6px;
    flex-shrink: 0;
  }
  .spark-sec-actions button {
    padding: 7px 11px;
    border-radius: 9px;
    border: 1px solid #cbd5e1;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    background: #f8fafc;
    color: #0f172a;
  }
  .spark-sec-actions button.btn-absent {
    background: #fee2e2;
    color: #b91c1c;
    border-color: #fca5a5;
  }
  .spark-sec-actions button.btn-absent.active {
    background: #dc2626;
    color: #ffffff;
    border-color: #dc2626;
  }
  .spark-sec-actions button.btn-present.active {
    background: #16a34a;
    color: #ffffff;
    border-color: #16a34a;
  }
</style>

<div id="sparkSecretModalBg" aria-hidden="true">
  <div id="sparkSecretCard">
    <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:1px solid #e5e7eb;margin-bottom:12px;">
      <div id="sparkSecTitle" style="font-size:15.5px;font-weight:800;color:#0f172a;">Fast Attendance</div>
      <div style="display:flex;gap:6px;align-items:center;">
        <button id="sparkSecLogoutBtn" type="button" style="display:none;padding:5px 9px;border-radius:8px;border:1px solid #cbd5e1;background:#f8fafc;color:#334155;font-size:11.5px;font-weight:700;cursor:pointer;">Logout</button>
        <button id="sparkSecCloseBtn" type="button" style="padding:6px 10px;border-radius:9px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-weight:800;cursor:pointer;">✕</button>
      </div>
    </div>

    <div id="sparkSecAuthView">
      <div class="spark-sec-tabs">
        <button id="sparkTabLoginBtn" type="button" class="active">Login</button>
        <button id="sparkTabRegisterBtn" type="button">Register</button>
      </div>

      <div id="sparkLoginForm">
        <input id="sparkLoginName" type="text" class="spark-sec-input" placeholder="Name" autocomplete="username">
        <input id="sparkLoginPass" type="password" class="spark-sec-input" placeholder="Password" autocomplete="current-password">
        <button id="sparkDoLoginBtn" type="button" style="width:100%;padding:10px;border:none;border-radius:10px;background:#0f172a;color:#fff;font-weight:700;cursor:pointer;">Continue</button>
      </div>

      <div id="sparkRegisterForm" style="display:none;">
        <input id="sparkRegName" type="text" class="spark-sec-input" placeholder="New Name" autocomplete="off">
        <input id="sparkRegPass" type="password" class="spark-sec-input" placeholder="Create Password" autocomplete="new-password">
        <button id="sparkDoRegisterBtn" type="button" style="width:100%;padding:10px;border:none;border-radius:10px;background:#1d4ed8;color:#fff;font-weight:700;cursor:pointer;">Register &amp; Continue</button>
      </div>

      <div id="sparkSecAuthErr" style="color:#dc2626;font-size:12px;font-weight:600;margin-top:8px;min-height:16px;"></div>
    </div>

    <div id="sparkSecSheetView" style="display:none;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;background:#fff;padding:8px 10px;border-radius:12px;border:1px solid #e2e8f0;">
        <span id="sparkActiveUserBadge" style="font-size:12px;font-weight:700;color:#334155;"></span>
        <input id="sparkSecDateInput" type="date" style="padding:6px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;background:#f8fafc;color:#0f172a;">
      </div>

      <div class="spark-sec-stats">
        <div class="spark-sec-stat-box">
          <div id="sparkSecAbsentCnt" class="spark-sec-stat-num" style="color:#dc2626;">0</div>
          <div class="spark-sec-stat-lbl">Absent</div>
        </div>
        <div class="spark-sec-stat-box">
          <div id="sparkSecPresentCnt" class="spark-sec-stat-num" style="color:#16a34a;">0</div>
          <div class="spark-sec-stat-lbl">Present</div>
        </div>
        <div class="spark-sec-stat-box">
          <div id="sparkSecBlankCnt" class="spark-sec-stat-num" style="color:#475569;">13</div>
          <div class="spark-sec-stat-lbl">Blank</div>
        </div>
      </div>

      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px;">
        <button id="sparkSecAllAbsentBtn" type="button" style="padding:6px 10px;border-radius:8px;font-size:12px;font-weight:700;cursor:pointer;border:1px solid #fecaca;background:#fef2f2;color:#b91c1c;">Mark All Absent</button>
        <button id="sparkSecResetBlankBtn" type="button" style="padding:6px 10px;border-radius:8px;font-size:12px;font-weight:700;cursor:pointer;border:1px solid #cbd5e1;background:#ffffff;color:#0f172a;">Blank</button>
      </div>

      <div id="sparkSecListBox"></div>

      <div style="display:flex;gap:8px;margin-top:10px;">
        <button id="sparkSecSaveBtn" type="button" style="flex:1;padding:10px 12px;border:none;border-radius:11px;background:#0f172a;color:#fff;font-weight:700;cursor:pointer;">Save</button>
        <button id="sparkSecSaveImgBtn" type="button" style="flex:1;padding:10px 12px;border:none;border-radius:11px;background:#b91c1c;color:#fff;font-weight:700;cursor:pointer;">Save Image</button>
        <button id="sparkSecWaBtn" type="button" style="flex:1;padding:10px 12px;border:none;border-radius:11px;background:#15803d;color:#fff;font-weight:700;cursor:pointer;">WhatsApp</button>
      </div>
      <div id="sparkSecMsg" style="font-size:12px;font-weight:600;color:#15803d;margin-top:8px;min-height:16px;"></div>
    </div>
  </div>
</div>

<script>
(function(){
  var DEFAULT_NAME_NORM = "shashikala";
  var DEFAULT_PASS = "0707";
  var USERS_KEY = "spark_em_sec_users_v1";
  var SESSION_KEY = "spark_em_sec_session_v1";
  var ATT_KEY = "spark_em_sec_attendance_v1";

  var FIXED_STUDENTS = [
    "Adarsh",
    "Sanketh",
    "Manish",
    "Keerthan",
    "Shashwath",
    "Sagar",
    "Rahil",
    "Vishwa",
    "Neeraj",
    "Shushanth",
    "Bhavish",
    "Divya",
    "Ajay Naik"
  ];

  var currentDate = new Date().toISOString().slice(0, 10);
  var draftMap = {};

  function readJson(key, fallback){
    try {
      return JSON.parse(localStorage.getItem(key) || JSON.stringify(fallback));
    } catch(e){
      return fallback;
    }
  }

  function writeJson(key, val){
    try {
      localStorage.setItem(key, JSON.stringify(val));
    } catch(e){}
  }

  function getUsers(){
    return readJson(USERS_KEY, {});
  }

  function saveUser(name, pass){
    var users = getUsers();
    var k = String(name || "").trim().toLowerCase();
    users[k] = {
      name: String(name || "").trim(),
      pass: String(pass || "").trim()
    };
    writeJson(USERS_KEY, users);
  }

  function getSession(){
    return readJson(SESSION_KEY, null);
  }

  function setSession(name){
    writeJson(SESSION_KEY, { name: String(name || "").trim(), loggedIn: true });
  }

  function clearSession(){
    try {
      localStorage.removeItem(SESSION_KEY);
    } catch(e){}
  }

  function verifyCredentials(name, pass){
    var cleanName = String(name || "").trim();
    var cleanPass = String(pass || "").trim();
    if(!cleanName || !cleanPass) return false;
    var norm = cleanName.toLowerCase();
    if(norm === DEFAULT_NAME_NORM && cleanPass === DEFAULT_PASS){
      return true;
    }
    var users = getUsers();
    if(users[norm] && users[norm].pass === cleanPass){
      return true;
    }
    return false;
  }

  function getAttStorageKey(userName){
    return ATT_KEY + "_" + String(userName || "").trim().toLowerCase();
  }

  function loadDateData(userName, dateStr){
    var all = readJson(getAttStorageKey(userName), {});
    var saved = all[dateStr] || {};
    var next = {};
    FIXED_STUDENTS.forEach(function(st){
      next[st] = (saved[st] === "Present" || saved[st] === "Absent") ? saved[st] : "";
    });
    draftMap = next;
    renderRows();
  }

  function updateCounts(){
    var abs = 0, pre = 0, blk = 0;
    FIXED_STUDENTS.forEach(function(st){
      var v = draftMap[st] || "";
      if(v === "Absent") abs++;
      else if(v === "Present") pre++;
      else blk++;
    });
    var aEl = document.getElementById("sparkSecAbsentCnt");
    var pEl = document.getElementById("sparkSecPresentCnt");
    var bEl = document.getElementById("sparkSecBlankCnt");
    if(aEl) aEl.textContent = String(abs);
    if(pEl) pEl.textContent = String(pre);
    if(bEl) bEl.textContent = String(blk);
  }

  function renderRows(){
    var box = document.getElementById("sparkSecListBox");
    if(!box) return;
    box.innerHTML = "";

    FIXED_STUDENTS.forEach(function(name, idx){
      var status = draftMap[name] || "";
      var row = document.createElement("div");
      row.className = "spark-sec-row" + (status === "Absent" ? " is-absent" : (status === "Present" ? " is-present" : ""));

      var left = document.createElement("div");
      var nm = document.createElement("div");
      nm.className = "spark-sec-name";
      nm.textContent = (idx + 1) + ". " + name;

      var tg = document.createElement("div");
      tg.className = "spark-sec-tag";
      tg.textContent = status ? status : "Blank";

      left.appendChild(nm);
      left.appendChild(tg);

      var actions = document.createElement("div");
      actions.className = "spark-sec-actions";

      var absBtn = document.createElement("button");
      absBtn.type = "button";
      absBtn.className = "btn-absent" + (status === "Absent" ? " active" : "");
      absBtn.textContent = "Absent";
      absBtn.onclick = function(){
        draftMap[name] = (draftMap[name] === "Absent") ? "" : "Absent";
        renderRows();
      };

      var preBtn = document.createElement("button");
      preBtn.type = "button";
      preBtn.className = "btn-present" + (status === "Present" ? " active" : "");
      preBtn.textContent = "Present";
      preBtn.onclick = function(){
        draftMap[name] = (draftMap[name] === "Present") ? "" : "Present";
        renderRows();
      };

      actions.appendChild(absBtn);
      actions.appendChild(preBtn);
      row.appendChild(left);
      row.appendChild(actions);
      box.appendChild(row);
    });

    updateCounts();
  }

  function getAbsentOnly(){
    return FIXED_STUDENTS.filter(function(n){
      return draftMap[n] === "Absent";
    });
  }

  function createAbsentOnlyCanvas(userName, dateStr, absentList){
    var canvas = document.createElement("canvas");
    var width = 1080;
    var rowH = 74;
    var topH = 240;
    var botH = 110;
    var midH = Math.max(220, absentList.length * rowH + 50);
    canvas.width = width;
    canvas.height = topH + midH + botH;

    var ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fcfbf8";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = "#0f172a";
    ctx.fillRect(0, 0, width, 165);

    ctx.fillStyle = "#fca5a5";
    ctx.font = "bold 26px sans-serif";
    ctx.fillText("ABSENT LIST", 54, 62);

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 40px sans-serif";
    ctx.fillText((userName || "Attendance") + " · " + dateStr, 54, 120);

    ctx.fillStyle = "#334155";
    ctx.font = "bold 28px sans-serif";
    ctx.fillText("Total Absent: " + absentList.length, 54, 212);

    var y = topH + 14;
    if(!absentList.length){
      ctx.fillStyle = "#15803d";
      ctx.font = "bold 34px sans-serif";
      ctx.fillText("None Absent", 54, y + 54);
    } else {
      absentList.forEach(function(name, i){
        ctx.fillStyle = "#fff5f5";
        ctx.fillRect(54, y, width - 108, rowH - 12);
        ctx.strokeStyle = "#fecaca";
        ctx.lineWidth = 2;
        ctx.strokeRect(54, y, width - 108, rowH - 12);

        ctx.fillStyle = "#b91c1c";
        ctx.font = "bold 32px sans-serif";
        ctx.fillText((i + 1) + ". " + name, 78, y + 40);

        ctx.fillStyle = "#dc2626";
        ctx.font = "bold 22px sans-serif";
        ctx.fillText("ABSENT", width - 195, y + 39);

        y += rowH;
      });
    }

    ctx.fillStyle = "#64748b";
    ctx.font = "600 22px sans-serif";
    ctx.fillText(dateStr, 54, canvas.height - 42);

    return canvas;
  }

  function downloadCanvasToGallery(canvas, dateStr){
    var url = canvas.toDataURL("image/png");
    var a = document.createElement("a");
    a.download = "Absent_" + dateStr + ".png";
    a.href = url;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  }

  function showAuthenticatedSheet(userName){
    var authView = document.getElementById("sparkSecAuthView");
    var sheetView = document.getElementById("sparkSecSheetView");
    var badge = document.getElementById("sparkActiveUserBadge");
    var logoutBtn = document.getElementById("sparkSecLogoutBtn");
    var dateInp = document.getElementById("sparkSecDateInput");
    var msg = document.getElementById("sparkSecMsg");

    if(authView) authView.style.display = "none";
    if(sheetView) sheetView.style.display = "block";
    if(logoutBtn) logoutBtn.style.display = "inline-block";
    if(badge) badge.textContent = userName;
    if(msg) msg.textContent = "";

    currentDate = new Date().toISOString().slice(0, 10);
    if(dateInp){
      dateInp.value = currentDate;
      dateInp.onchange = function(){
        currentDate = dateInp.value || new Date().toISOString().slice(0, 10);
        if(msg) msg.textContent = "";
        loadDateData(userName, currentDate);
      };
    }
    loadDateData(userName, currentDate);
  }

  function showAuthScreen(){
    var authView = document.getElementById("sparkSecAuthView");
    var sheetView = document.getElementById("sparkSecSheetView");
    var logoutBtn = document.getElementById("sparkSecLogoutBtn");
    var lName = document.getElementById("sparkLoginName");
    var lPass = document.getElementById("sparkLoginPass");
    var rName = document.getElementById("sparkRegName");
    var rPass = document.getElementById("sparkRegPass");
    var err = document.getElementById("sparkSecAuthErr");

    if(authView) authView.style.display = "block";
    if(sheetView) sheetView.style.display = "none";
    if(logoutBtn) logoutBtn.style.display = "none";
    if(lName) lName.value = "";
    if(lPass) lPass.value = "";
    if(rName) rName.value = "";
    if(rPass) rPass.value = "";
    if(err) err.textContent = "";
  }

  function openModal(){
    var bg = document.getElementById("sparkSecretModalBg");
    if(!bg) return;
    var sess = getSession();
    if(sess && sess.loggedIn && sess.name){
      showAuthenticatedSheet(sess.name);
    } else {
      showAuthScreen();
    }
    bg.classList.add("open");
  }

  function placeFastAttendanceButton(){
    var oldBottom = document.getElementById("sparkMamBtn");
    if(oldBottom && oldBottom.parentNode) oldBottom.parentNode.removeChild(oldBottom);

    if(document.getElementById("sparkFastAttBtn")) return;

    var allBtns = Array.prototype.slice.call(document.querySelectorAll("button, a, div[role='button']"));
    var lbBtn = null;
    for(var i = 0; i < allBtns.length; i++){
      var t = (allBtns[i].innerText || "").trim().toLowerCase();
      if(t.indexOf("leaderboard") !== -1){
        lbBtn = allBtns[i];
        break;
      }
    }

    var btn = document.createElement("button");
    btn.id = "sparkFastAttBtn";
    btn.type = "button";
    btn.textContent = "Fast Attendance";
    btn.onclick = openModal;

    if(lbBtn && lbBtn.parentNode){
      var parent = lbBtn.parentNode;
      parent.style.display = "flex";
      parent.style.flexWrap = "wrap";
      parent.style.alignItems = "center";
      parent.style.gap = "10px";
      if(lbBtn.nextSibling){
        parent.insertBefore(btn, lbBtn.nextSibling);
      } else {
        parent.appendChild(btn);
      }
    }
  }

  document.addEventListener("DOMContentLoaded", function(){
    placeFastAttendanceButton();

    var closeBtn = document.getElementById("sparkSecCloseBtn");
    if(closeBtn){
      closeBtn.onclick = function(){
        var bg = document.getElementById("sparkSecretModalBg");
        if(bg) bg.classList.remove("open");
      };
    }

    var logoutBtn = document.getElementById("sparkSecLogoutBtn");
    if(logoutBtn){
      logoutBtn.onclick = function(){
        clearSession();
        showAuthScreen();
      };
    }

    var tabLogin = document.getElementById("sparkTabLoginBtn");
    var tabReg = document.getElementById("sparkTabRegisterBtn");
    var formLogin = document.getElementById("sparkLoginForm");
    var formReg = document.getElementById("sparkRegisterForm");
    var errBox = document.getElementById("sparkSecAuthErr");

    if(tabLogin && tabReg){
      tabLogin.onclick = function(){
        tabLogin.classList.add("active");
        tabReg.classList.remove("active");
        if(formLogin) formLogin.style.display = "block";
        if(formReg) formReg.style.display = "none";
        if(errBox) errBox.textContent = "";
      };
      tabReg.onclick = function(){
        tabReg.classList.add("active");
        tabLogin.classList.remove("active");
        if(formReg) formReg.style.display = "block";
        if(formLogin) formLogin.style.display = "none";
        if(errBox) errBox.textContent = "";
      };
    }

    var doLoginBtn = document.getElementById("sparkDoLoginBtn");
    if(doLoginBtn){
      doLoginBtn.onclick = function(){
        var n = (document.getElementById("sparkLoginName").value || "").trim();
        var p = (document.getElementById("sparkLoginPass").value || "").trim();
        if(verifyCredentials(n, p)){
          setSession(n);
          showAuthenticatedSheet(n);
        } else if(errBox){
          errBox.textContent = "Invalid details";
        }
      };
    }

    var doRegBtn = document.getElementById("sparkDoRegisterBtn");
    if(doRegBtn){
      doRegBtn.onclick = function(){
        var n = (document.getElementById("sparkRegName").value || "").trim();
        var p = (document.getElementById("sparkRegPass").value || "").trim();
        if(!n || !p){
          if(errBox) errBox.textContent = "Enter name and password";
          return;
        }
        saveUser(n, p);
        setSession(n);
        showAuthenticatedSheet(n);
      };
    }

    var allAbsBtn = document.getElementById("sparkSecAllAbsentBtn");
    if(allAbsBtn){
      allAbsBtn.onclick = function(){
        FIXED_STUDENTS.forEach(function(st){ draftMap[st] = "Absent"; });
        renderRows();
      };
    }

    var rstBlankBtn = document.getElementById("sparkSecResetBlankBtn");
    if(rstBlankBtn){
      rstBlankBtn.onclick = function(){
        FIXED_STUDENTS.forEach(function(st){ draftMap[st] = ""; });
        renderRows();
      };
    }

    var saveBtn = document.getElementById("sparkSecSaveBtn");
    if(saveBtn){
      saveBtn.onclick = function(){
        var sess = getSession();
        if(!sess || !sess.name) return;
        var all = readJson(getAttStorageKey(sess.name), {});
        all[currentDate] = Object.assign({}, draftMap);
        writeJson(getAttStorageKey(sess.name), all);
        var msg = document.getElementById("sparkSecMsg");
        if(msg) msg.textContent = "Saved";
      };
    }

    var saveImgBtn = document.getElementById("sparkSecSaveImgBtn");
    if(saveImgBtn){
      saveImgBtn.onclick = function(){
        var sess = getSession();
        var uName = (sess && sess.name) ? sess.name : "";
        var absList = getAbsentOnly();
        var canvas = createAbsentOnlyCanvas(uName, currentDate, absList);
        if(navigator.canShare && canvas.toBlob){
          canvas.toBlob(function(blob){
            if(blob){
              var file = new File([blob], "Absent_" + currentDate + ".png", { type: "image/png" });
              if(navigator.canShare({ files: [file] }) && navigator.share){
                navigator.share({ files: [file] }).catch(function(){
                  downloadCanvasToGallery(canvas, currentDate);
                });
                return;
              }
            }
            downloadCanvasToGallery(canvas, currentDate);
          }, "image/png");
        } else {
          downloadCanvasToGallery(canvas, currentDate);
        }
        var msg = document.getElementById("sparkSecMsg");
        if(msg) msg.textContent = "Saved to gallery";
      };
    }

    var waBtn = document.getElementById("sparkSecWaBtn");
    if(waBtn){
      waBtn.onclick = function(){
        var sess = getSession();
        var uName = (sess && sess.name) ? sess.name : "";
        var absList = getAbsentOnly();
        var canvas = createAbsentOnlyCanvas(uName, currentDate, absList);
        downloadCanvasToGallery(canvas, currentDate);

        var textLines = ["Absent (" + currentDate + "):"];
        if(!absList.length){
          textLines.push("None");
        } else {
          absList.forEach(function(n, i){ textLines.push((i + 1) + ". " + n); });
        }
        var txt = textLines.join("\n");

        if(navigator.share && canvas.toBlob){
          canvas.toBlob(function(blob){
            if(blob && navigator.canShare){
              var file = new File([blob], "Absent_" + currentDate + ".png", { type: "image/png" });
              if(navigator.canShare({ files: [file] })){
                navigator.share({ files: [file], text: txt }).catch(function(){
                  window.open("https://wa.me/?text=" + encodeURIComponent(txt), "_blank");
                });
                return;
              }
            }
            window.open("https://wa.me/?text=" + encodeURIComponent(txt), "_blank");
          }, "image/png");
        } else {
          window.open("https://wa.me/?text=" + encodeURIComponent(txt), "_blank");
        }
      };
    }
  });

  setTimeout(placeFastAttendanceButton, 400);
  setTimeout(placeFastAttendanceButton, 1200);
  setInterval(placeFastAttendanceButton, 2500);
})();
</script>
<!-- SPARK_SECRET_FAST_ATT_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", secret_att_block + "\n</body>", 1)
else:
    html = html + secret_att_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add secret login, register, saved session, and absent-only gallery/WhatsApp export" && git push')
print("SECRET FAST ATTENDANCE PUSHED! v=", ver)
