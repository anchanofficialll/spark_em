import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_SHASHIKALA_UI_START -->.*?<!-- SPARK_SHASHIKALA_UI_END -->', '', html, flags=re.S)

updated_ui = r"""
<!-- SPARK_SHASHIKALA_UI_START -->
<style id="sparkShashikalaUiCss">
  #sparkMamBtn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 8px 14px;
    margin: 6px 4px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: #1e293b;
    color: #f8fafc;
  }
  #sparkMamModalBackdrop {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 99999;
    background: rgba(15, 23, 42, 0.78);
    align-items: center;
    justify-content: center;
    padding: 12px;
  }
  #sparkMamModalBackdrop.open {
    display: flex;
  }
  #sparkMamModalCard {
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
  .spark-mam-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
    padding-bottom: 10px;
    border-bottom: 1px solid #e5e7eb;
    margin-bottom: 12px;
  }
  .spark-mam-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 10px;
  }
  .spark-mam-stat-box {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 8px;
    text-align: center;
  }
  .spark-mam-stat-num {
    font-size: 16px;
    font-weight: 800;
    line-height: 1.1;
  }
  .spark-mam-stat-lbl {
    font-size: 11px;
    color: #64748b;
    margin-top: 2px;
    font-weight: 600;
  }
  .spark-mam-quickbar {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    margin-bottom: 10px;
  }
  .spark-mam-quickbar button {
    padding: 6px 10px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    border: 1px solid #cbd5e1;
    background: #ffffff;
    color: #0f172a;
  }
  .spark-mam-quickbar button.absent-all-btn {
    background: #fef2f2;
    color: #b91c1c;
    border-color: #fecaca;
  }
  .spark-mam-row {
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
  .spark-mam-row.is-absent {
    background: #fff5f5;
    border-color: #fecaca;
  }
  .spark-mam-row.is-present {
    background: #f0fdf4;
    border-color: #bbf7d0;
  }
  .spark-mam-name {
    font-size: 13.5px;
    font-weight: 700;
    color: #0f172a;
  }
  .spark-mam-tag {
    font-size: 11px;
    font-weight: 700;
    margin-top: 2px;
    color: #64748b;
  }
  .spark-mam-row.is-absent .spark-mam-tag {
    color: #dc2626;
  }
  .spark-mam-row.is-present .spark-mam-tag {
    color: #15803d;
  }
  .spark-mam-actions {
    display: flex;
    gap: 6px;
    flex-shrink: 0;
  }
  .spark-mam-actions button {
    padding: 7px 11px;
    border-radius: 9px;
    border: 1px solid #cbd5e1;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    background: #f8fafc;
    color: #0f172a;
  }
  .spark-mam-actions button.btn-absent {
    background: #fee2e2;
    color: #b91c1c;
    border-color: #fca5a5;
  }
  .spark-mam-actions button.btn-absent.active {
    background: #dc2626;
    color: #ffffff;
    border-color: #dc2626;
  }
  .spark-mam-actions button.btn-present.active {
    background: #16a34a;
    color: #ffffff;
    border-color: #16a34a;
  }
</style>

<div id="sparkMamModalBackdrop" aria-hidden="true">
  <div id="sparkMamModalCard">
    <div class="spark-mam-header">
      <div>
        <div style="font-size:16px;font-weight:800;color:#0f172a;">Shashikala Mam Attendance</div>
        <div style="font-size:12px;color:#475569;">Faculty: Shashikala · PIN: 0707 · 13 Students</div>
      </div>
      <button id="sparkMamCloseBtn" type="button" style="padding:6px 10px;border-radius:9px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-weight:800;cursor:pointer;">✕</button>
    </div>

    <div id="sparkMamPinBox" style="margin-bottom:10px;">
      <label style="display:block;font-size:12px;font-weight:700;margin-bottom:5px;color:#334155;">Enter PIN (0707)</label>
      <div style="display:flex;gap:8px;">
        <input id="sparkMamPinInput" type="password" inputmode="numeric" maxlength="6" placeholder="0707" style="flex:1;padding:10px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:14px;background:#fff;color:#0f172a;">
        <button id="sparkMamUnlockBtn" type="button" style="padding:10px 16px;border:none;border-radius:10px;background:#0f172a;color:#fff;font-weight:700;cursor:pointer;">Unlock</button>
      </div>
      <div id="sparkMamPinErr" style="color:#dc2626;font-size:12px;font-weight:600;margin-top:5px;"></div>
    </div>

    <div id="sparkMamPanel" style="display:none;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;background:#fff;padding:8px 10px;border-radius:12px;border:1px solid #e2e8f0;">
        <label style="font-size:12px;font-weight:700;color:#334155;">Date (Fresh / Blank per date):</label>
        <input id="sparkMamDateInput" type="date" style="padding:6px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;background:#f8fafc;color:#0f172a;">
      </div>

      <div class="spark-mam-stats">
        <div class="spark-mam-stat-box">
          <div id="sparkStatAbsent" class="spark-mam-stat-num" style="color:#dc2626;">0</div>
          <div class="spark-mam-stat-lbl">Absent</div>
        </div>
        <div class="spark-mam-stat-box">
          <div id="sparkStatPresent" class="spark-mam-stat-num" style="color:#16a34a;">0</div>
          <div class="spark-mam-stat-lbl">Present</div>
        </div>
        <div class="spark-mam-stat-box">
          <div id="sparkStatBlank" class="spark-mam-stat-num" style="color:#475569;">13</div>
          <div class="spark-mam-stat-lbl">Blank</div>
        </div>
      </div>

      <div class="spark-mam-quickbar">
        <button id="sparkMarkAllAbsentBtn" type="button" class="absent-all-btn">Mark All Absent</button>
        <button id="sparkClearDateBtn" type="button">Reset Blank</button>
      </div>

      <div id="sparkMamListContainer"></div>

      <div style="display:flex;gap:8px;margin-top:12px;">
        <button id="sparkMamSaveBtn" type="button" style="flex:1;padding:10px 12px;border:none;border-radius:11px;background:#0f172a;color:#fff;font-weight:700;cursor:pointer;">Save Attendance</button>
        <button id="sparkMamCopyBtn" type="button" style="padding:10px 14px;border:1px solid #cbd5e1;border-radius:11px;background:#ffffff;color:#0f172a;font-weight:700;cursor:pointer;">Copy</button>
      </div>
      <div id="sparkMamStatusMsg" style="font-size:12px;font-weight:600;color:#15803d;margin-top:8px;min-height:16px;"></div>
    </div>
  </div>
</div>

<script>
(function(){
  var PIN_CODE = "0707";
  var TEACHER_NAME = "Shashikala";
  var STORAGE_KEY = "spark_em_shashikala_attendance_v1";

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
  window.sparkMamStudentsList = FIXED_STUDENTS.slice();

  var currentDate = new Date().toISOString().slice(0, 10);
  var draftMap = {};

  function readAll(){
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    } catch(e){
      return {};
    }
  }

  function writeAll(obj){
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
    } catch(e){}
  }

  function updateStats(){
    var absCount = 0, preCount = 0, blkCount = 0;
    FIXED_STUDENTS.forEach(function(name){
      var v = draftMap[name] || "";
      if(v === "Absent") absCount++;
      else if(v === "Present") preCount++;
      else blkCount++;
    });
    var aEl = document.getElementById("sparkStatAbsent");
    var pEl = document.getElementById("sparkStatPresent");
    var bEl = document.getElementById("sparkStatBlank");
    if(aEl) aEl.textContent = String(absCount);
    if(pEl) pEl.textContent = String(preCount);
    if(bEl) bEl.textContent = String(blkCount);
  }

  function loadDateBlankOrSaved(dateStr){
    var all = readAll();
    var saved = all[dateStr] || {};
    var map = {};
    FIXED_STUDENTS.forEach(function(name){
      map[name] = (saved[name] === "Present" || saved[name] === "Absent") ? saved[name] : "";
    });
    draftMap = map;
    renderStudentRows();
  }

  function renderStudentRows(){
    var box = document.getElementById("sparkMamListContainer");
    if(!box) return;
    box.innerHTML = "";

    FIXED_STUDENTS.forEach(function(name, idx){
      var status = draftMap[name] || "";
      var row = document.createElement("div");
      row.className = "spark-mam-row" + (status === "Absent" ? " is-absent" : (status === "Present" ? " is-present" : ""));

      var left = document.createElement("div");
      var nm = document.createElement("div");
      nm.className = "spark-mam-name";
      nm.textContent = (idx + 1) + ". " + name;

      var tg = document.createElement("div");
      tg.className = "spark-mam-tag";
      tg.textContent = status ? status : "Blank (Unmarked)";

      left.appendChild(nm);
      left.appendChild(tg);

      var actions = document.createElement("div");
      actions.className = "spark-mam-actions";

      var absBtn = document.createElement("button");
      absBtn.type = "button";
      absBtn.className = "btn-absent" + (status === "Absent" ? " active" : "");
      absBtn.textContent = "Absent";
      absBtn.onclick = function(){
        draftMap[name] = (draftMap[name] === "Absent") ? "" : "Absent";
        renderStudentRows();
      };

      var preBtn = document.createElement("button");
      preBtn.type = "button";
      preBtn.className = "btn-present" + (status === "Present" ? " active" : "");
      preBtn.textContent = "Present";
      preBtn.onclick = function(){
        draftMap[name] = (draftMap[name] === "Present") ? "" : "Present";
        renderStudentRows();
      };

      actions.appendChild(absBtn);
      actions.appendChild(preBtn);
      row.appendChild(left);
      row.appendChild(actions);
      box.appendChild(row);
    });

    updateStats();
  }

  function placeMamButtonInOptions(){
    if(document.getElementById("sparkMamBtn")) return;
    var btn = document.createElement("button");
    btn.id = "sparkMamBtn";
    btn.type = "button";
    btn.textContent = "Shashikala Mam Attendance";
    btn.onclick = openMamModal;

    var candidates = document.querySelectorAll("div, section");
    var target = null;
    for(var i = 0; i < candidates.length; i++){
      var t = (candidates[i].innerText || "").toLowerCase();
      if((t.indexOf("key") !== -1 || t.indexOf("option") !== -1) && candidates[i].children.length > 0 && candidates[i].children.length < 25){
        target = candidates[i];
        break;
      }
    }
    if(target){
      target.appendChild(btn);
    } else if(document.body){
      document.body.appendChild(btn);
    }
  }

  function openMamModal(){
    var backdrop = document.getElementById("sparkMamModalBackdrop");
    var pinBox = document.getElementById("sparkMamPinBox");
    var panel = document.getElementById("sparkMamPanel");
    var pinInput = document.getElementById("sparkMamPinInput");
    var pinErr = document.getElementById("sparkMamPinErr");
    var dateInput = document.getElementById("sparkMamDateInput");
    var statusMsg = document.getElementById("sparkMamStatusMsg");

    if(pinInput) pinInput.value = "";
    if(pinErr) pinErr.textContent = "";
    if(statusMsg) statusMsg.textContent = "";
    if(pinBox) pinBox.style.display = "block";
    if(panel) panel.style.display = "none";
    if(dateInput){
      dateInput.value = currentDate;
      dateInput.onchange = function(){
        currentDate = dateInput.value || new Date().toISOString().slice(0, 10);
        if(statusMsg) statusMsg.textContent = "";
        loadDateBlankOrSaved(currentDate);
      };
    }
    if(backdrop) backdrop.classList.add("open");
  }

  function closeMamModal(){
    var backdrop = document.getElementById("sparkMamModalBackdrop");
    if(backdrop) backdrop.classList.remove("open");
  }

  document.addEventListener("DOMContentLoaded", function(){
    placeMamButtonInOptions();

    var closeBtn = document.getElementById("sparkMamCloseBtn");
    if(closeBtn) closeBtn.onclick = closeMamModal;

    var unlockBtn = document.getElementById("sparkMamUnlockBtn");
    if(unlockBtn){
      unlockBtn.onclick = function(){
        var val = (document.getElementById("sparkMamPinInput").value || "").trim();
        var err = document.getElementById("sparkMamPinErr");
        if(val === PIN_CODE){
          if(err) err.textContent = "";
          document.getElementById("sparkMamPinBox").style.display = "none";
          document.getElementById("sparkMamPanel").style.display = "block";
          loadDateBlankOrSaved(currentDate);
        } else if(err){
          err.textContent = "Invalid PIN. Use 0707.";
        }
      };
    }

    var allAbsentBtn = document.getElementById("sparkMarkAllAbsentBtn");
    if(allAbsentBtn){
      allAbsentBtn.onclick = function(){
        FIXED_STUDENTS.forEach(function(name){ draftMap[name] = "Absent"; });
        renderStudentRows();
      };
    }

    var clearBtn = document.getElementById("sparkClearDateBtn");
    if(clearBtn){
      clearBtn.onclick = function(){
        FIXED_STUDENTS.forEach(function(name){ draftMap[name] = ""; });
        renderStudentRows();
      };
    }

    var saveBtn = document.getElementById("sparkMamSaveBtn");
    if(saveBtn){
      saveBtn.onclick = function(){
        var all = readAll();
        all[currentDate] = Object.assign({}, draftMap);
        writeAll(all);
        var msg = document.getElementById("sparkMamStatusMsg");
        if(msg) msg.textContent = "Saved for " + currentDate + " (" + TEACHER_NAME + " Mam).";
      };
    }

    var copyBtn = document.getElementById("sparkMamCopyBtn");
    if(copyBtn){
      copyBtn.onclick = function(){
        var absList = FIXED_STUDENTS.filter(function(n){ return draftMap[n] === "Absent"; });
        var preList = FIXED_STUDENTS.filter(function(n){ return draftMap[n] === "Present"; });
        var lines = [
          TEACHER_NAME + " Mam Attendance (" + currentDate + ")",
          "Absent (" + absList.length + "): " + (absList.length ? absList.join(", ") : "None"),
          "Present (" + preList.length + "): " + (preList.length ? preList.join(", ") : "None")
        ];
        var text = lines.join("\n");
        if(navigator.clipboard && navigator.clipboard.writeText){
          navigator.clipboard.writeText(text).catch(function(){});
        }
        var msg = document.getElementById("sparkMamStatusMsg");
        if(msg) msg.textContent = "Attendance summary copied.";
      };
    }
  });

  setTimeout(placeMamButtonInOptions, 500);
  setTimeout(placeMamButtonInOptions, 1500);
})();
</script>
<!-- SPARK_SHASHIKALA_UI_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", updated_ui + "\n</body>", 1)
else:
    html = html + updated_ui

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add 13 students to Shashikala attendance with absent-first UI" && git push')
print("13 STUDENTS & ABSENT-FOCUSED UI PUSHED! v=", ver)
