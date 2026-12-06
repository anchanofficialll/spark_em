import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_CUSTOM_REG_STUDENTS_START -->.*?<!-- SPARK_CUSTOM_REG_STUDENTS_END -->', '', html, flags=re.S)

block = r"""
<!-- SPARK_CUSTOM_REG_STUDENTS_START -->
<script>
(function(){
  var DEFAULT_NORM = "shashikala";
  var DEFAULT_PASS = "0707";
  var USERS_KEY = "spark_em_sec_users_v1";
  var SESSION_KEY = "spark_em_sec_session_v1";
  var ATT_KEY = "spark_em_sec_attendance_v1";
  var CUSTOM_ROSTER_PREFIX = "spark_em_custom_roster_v1_";

  var FIXED_13_STUDENTS = [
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

  function readJson(k, fb){
    try { return JSON.parse(localStorage.getItem(k) || JSON.stringify(fb)); }
    catch(e){ return fb; }
  }

  function writeJson(k, v){
    try { localStorage.setItem(k, JSON.stringify(v)); }
    catch(e){}
  }

  function isDefaultFaculty(userName){
    return String(userName || "").trim().toLowerCase() === DEFAULT_NORM;
  }

  function getRosterKey(userName){
    return CUSTOM_ROSTER_PREFIX + String(userName || "").trim().toLowerCase();
  }

  function getRosterForUser(userName){
    if(isDefaultFaculty(userName)){
      return FIXED_13_STUDENTS.slice();
    }
    var list = readJson(getRosterKey(userName), []);
    return Array.isArray(list) ? list : [];
  }

  function saveRosterForUser(userName, list){
    if(isDefaultFaculty(userName)) return;
    writeJson(getRosterKey(userName), list);
  }

  function getAttKey(userName){
    return ATT_KEY + "_" + String(userName || "").trim().toLowerCase();
  }

  function ensureCustomAdderUi(){
    var sheetView = document.getElementById("sparkSecSheetView");
    var listBox = document.getElementById("sparkSecListBox");
    if(!sheetView || !listBox || document.getElementById("sparkCustomAddRow")) return;

    var addRow = document.createElement("div");
    addRow.id = "sparkCustomAddRow";
    addRow.style.cssText = "display:none;gap:6px;margin-bottom:10px;";

    var inp = document.createElement("input");
    inp.id = "sparkCustomStudentInput";
    inp.type = "text";
    inp.placeholder = "Add student name";
    inp.style.cssText = "flex:1;padding:8px 10px;border:1px solid #cbd5e1;border-radius:9px;font-size:13px;background:#fff;color:#0f172a;";

    var addBtn = document.createElement("button");
    addBtn.id = "sparkCustomAddBtn";
    addBtn.type = "button";
    addBtn.textContent = "Add";
    addBtn.style.cssText = "padding:8px 14px;border:none;border-radius:9px;background:#1d4ed8;color:#fff;font-weight:700;font-size:12.5px;cursor:pointer;";

    addRow.appendChild(inp);
    addRow.appendChild(addBtn);
    listBox.parentNode.insertBefore(addRow, listBox);

    addBtn.onclick = function(){
      var sess = readJson(SESSION_KEY, null);
      if(!sess || !sess.name || isDefaultFaculty(sess.name)) return;
      var val = (inp.value || "").trim();
      if(!val) return;
      var roster = getRosterForUser(sess.name);
      var exists = roster.some(function(n){ return n.toLowerCase() === val.toLowerCase(); });
      if(!exists){
        roster.push(val);
        saveRosterForUser(sess.name, roster);
      }
      inp.value = "";
      loadAndRender(sess.name, currentDate);
    };
  }

  function updateCountsForRoster(roster){
    var abs = 0, pre = 0, blk = 0;
    roster.forEach(function(st){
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

  function renderRosterRows(userName, roster){
    var box = document.getElementById("sparkSecListBox");
    if(!box) return;
    box.innerHTML = "";

    var isCustomUser = !isDefaultFaculty(userName);

    if(!roster.length){
      box.innerHTML = '<div style="font-size:12.5px;color:#64748b;background:#fff;border:1px dashed #cbd5e1;border-radius:10px;padding:12px;text-align:center;margin-bottom:8px;">No students added yet. Type a name above and tap Add.</div>';
      updateCountsForRoster(roster);
      return;
    }

    roster.forEach(function(name, idx){
      var status = draftMap[name] || "";
      var row = document.createElement("div");
      row.className = "spark-sec-row" + (status === "Absent" ? " is-absent" : (status === "Present" ? " is-present" : ""));
      row.dataset.studentName = name;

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
        renderRosterRows(userName, roster);
      };

      var preBtn = document.createElement("button");
      preBtn.type = "button";
      preBtn.className = "btn-present" + (status === "Present" ? " active" : "");
      preBtn.textContent = "Present";
      preBtn.onclick = function(){
        draftMap[name] = (draftMap[name] === "Present") ? "" : "Present";
        renderRosterRows(userName, roster);
      };

      actions.appendChild(absBtn);
      actions.appendChild(preBtn);

      if(isCustomUser){
        var delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.textContent = "✕";
        delBtn.title = "Remove";
        delBtn.onclick = function(){
          var nextRoster = roster.filter(function(_, i){ return i !== idx; });
          delete draftMap[name];
          saveRosterForUser(userName, nextRoster);
          renderRosterRows(userName, nextRoster);
        };
        actions.appendChild(delBtn);
      }

      row.appendChild(left);
      row.appendChild(actions);
      box.appendChild(row);
    });

    updateCountsForRoster(roster);
  }

  function loadAndRender(userName, dateStr){
    ensureCustomAdderUi();
    var addRow = document.getElementById("sparkCustomAddRow");
    if(addRow){
      addRow.style.display = isDefaultFaculty(userName) ? "none" : "flex";
    }

    var roster = getRosterForUser(userName);
    var all = readJson(getAttKey(userName), {});
    var saved = all[dateStr] || {};
    var next = {};
    roster.forEach(function(st){
      next[st] = (saved[st] === "Present" || saved[st] === "Absent") ? saved[st] : "";
    });
    draftMap = next;
    renderRosterRows(userName, roster);
  }

  function hookCustomRosterFlow(){
    ensureCustomAdderUi();
    var sess = readJson(SESSION_KEY, null);
    var sheetView = document.getElementById("sparkSecSheetView");
    if(sess && sess.loggedIn && sess.name && sheetView && sheetView.style.display !== "none"){
      var dateInp = document.getElementById("sparkSecDateInput");
      if(dateInp && dateInp.value){
        currentDate = dateInp.value;
      }
      var listBox = document.getElementById("sparkSecListBox");
      if(listBox && listBox.dataset.sparkRosterSyncedDate !== (sess.name + "|" + currentDate)){
        listBox.dataset.sparkRosterSyncedDate = sess.name + "|" + currentDate;
        loadAndRender(sess.name, currentDate);
      }
    }

    var saveBtn = document.getElementById("sparkSecSaveBtn");
    if(saveBtn && saveBtn.dataset.sparkCustomSaveBound !== "1"){
      saveBtn.dataset.sparkCustomSaveBound = "1";
      saveBtn.onclick = function(){
        var curSess = readJson(SESSION_KEY, null);
        if(!curSess || !curSess.name) return;
        var all = readJson(getAttKey(curSess.name), {});
        all[currentDate] = Object.assign({}, draftMap);
        writeJson(getAttKey(curSess.name), all);
        var msg = document.getElementById("sparkSecMsg");
        if(msg) msg.textContent = "Saved";
      };
    }

    var allAbsBtn = document.getElementById("sparkSecAllAbsentBtn");
    if(allAbsBtn && allAbsBtn.dataset.sparkCustomAbsBound !== "1"){
      allAbsBtn.dataset.sparkCustomAbsBound = "1";
      allAbsBtn.onclick = function(){
        var curSess = readJson(SESSION_KEY, null);
        if(!curSess || !curSess.name) return;
        var roster = getRosterForUser(curSess.name);
        roster.forEach(function(st){ draftMap[st] = "Absent"; });
        renderRosterRows(curSess.name, roster);
      };
    }

    var rstBtn = document.getElementById("sparkSecResetBlankBtn");
    if(rstBtn && rstBtn.dataset.sparkCustomRstBound !== "1"){
      rstBtn.dataset.sparkCustomRstBound = "1";
      rstBtn.onclick = function(){
        var curSess = readJson(SESSION_KEY, null);
        if(!curSess || !curSess.name) return;
        var roster = getRosterForUser(curSess.name);
        roster.forEach(function(st){ draftMap[st] = ""; });
        renderRosterRows(curSess.name, roster);
      };
    }
  }

  setInterval(hookCustomRosterFlow, 250);
})();
</script>
<!-- SPARK_CUSTOM_REG_STUDENTS_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", block + "\n</body>", 1)
else:
    html = html + block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Keep 13 students for default login and allow custom student list for registered users" && git push')
print("CUSTOM REGISTERED USER STUDENT LIST PUSHED! v=", ver)
