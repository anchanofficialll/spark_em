import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_MAM_ATTENDANCE_START -->.*?<!-- SPARK_MAM_ATTENDANCE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_SHASHIKALA_UI_START -->.*?<!-- SPARK_SHASHIKALA_UI_END -->', '', html, flags=re.S)

shashikala_ui = r"""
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
    font-weight: 600;
    cursor: pointer;
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: rgba(30, 41, 59, 0.9);
    color: #f8fafc;
  }
  #sparkMamModalBackdrop {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 99999;
    background: rgba(15, 23, 42, 0.72);
    align-items: center;
    justify-content: center;
    padding: 14px;
  }
  #sparkMamModalBackdrop.open {
    display: flex;
  }
  #sparkMamModalCard {
    width: 100%;
    max-width: 440px;
    max-height: 86vh;
    overflow-y: auto;
    background: #ffffff;
    color: #0f172a;
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.35);
    font-family: inherit;
  }
  .spark-mam-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 10px;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    margin-bottom: 8px;
    background: #f8fafc;
  }
  .spark-mam-actions button {
    padding: 5px 10px;
    border-radius: 8px;
    border: 1px solid #cbd5e1;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    background: #fff;
    color: #0f172a;
  }
  .spark-mam-actions button.active-present {
    background: #16a34a;
    color: #fff;
    border-color: #16a34a;
  }
  .spark-mam-actions button.active-absent {
    background: #dc2626;
    color: #fff;
    border-color: #dc2626;
  }
</style>

<div id="sparkMamModalBackdrop" aria-hidden="true">
  <div id="sparkMamModalCard">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
      <div>
        <div style="font-size:16px;font-weight:700;">Shashikala Mam Attendance</div>
        <div style="font-size:12px;color:#475569;">Protected Attendance Panel (PIN: 0707)</div>
      </div>
      <button id="sparkMamCloseBtn" type="button" style="padding:6px 10px;border-radius:8px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-weight:700;cursor:pointer;">✕</button>
    </div>

    <div id="sparkMamPinBox" style="margin-bottom:12px;">
      <label style="display:block;font-size:12px;font-weight:600;margin-bottom:4px;">Enter PIN (0707)</label>
      <div style="display:flex;gap:8px;">
        <input id="sparkMamPinInput" type="password" inputmode="numeric" maxlength="6" placeholder="0707" style="flex:1;padding:9px 10px;border:1px solid #cbd5e1;border-radius:10px;font-size:14px;">
        <button id="sparkMamUnlockBtn" type="button" style="padding:9px 14px;border:none;border-radius:10px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer;">Unlock</button>
      </div>
      <div id="sparkMamPinErr" style="color:#dc2626;font-size:12px;margin-top:4px;"></div>
    </div>

    <div id="sparkMamPanel" style="display:none;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px;">
        <label style="font-size:12px;font-weight:600;">Date (Blank / Fresh per date):</label>
        <input id="sparkMamDateInput" type="date" style="padding:6px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:13px;">
      </div>

      <div id="sparkMamListContainer"></div>

      <div style="display:flex;gap:8px;margin-top:12px;">
        <button id="sparkMamSaveBtn" type="button" style="flex:1;padding:9px 12px;border:none;border-radius:10px;background:#0f172a;color:#fff;font-weight:600;cursor:pointer;">Save Attendance</button>
        <button id="sparkMamCopyBtn" type="button" style="padding:9px 12px;border:1px solid #cbd5e1;border-radius:10px;background:#f8fafc;color:#0f172a;font-weight:600;cursor:pointer;">Copy</button>
      </div>
      <div id="sparkMamStatusMsg" style="font-size:12px;color:#15803d;margin-top:8px;min-height:16px;"></div>
    </div>
  </div>
</div>

<script>
(function(){
  var PIN_CODE = "0707";
  var TEACHER_NAME = "Shashikala";
  var STORAGE_KEY = "spark_em_shashikala_attendance_v1";

  // Fixed student list provided by you (only these students appear in the attendance list)
  var FIXED_STUDENTS = window.sparkMamStudentsList || [
    "Student 1",
    "Student 2",
    "Student 3",
    "Student 4",
    "Student 5"
  ];

  var currentDate = new Date().toISOString().slice(0, 10);
  var draftMap = {}; // starts blank/unmarked for any new or unselected date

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

  function loadDateBlankOrSaved(dateStr){
    var all = readAll();
    // If no saved record exists for this date, keep it blank ("") so Mam marks fresh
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

    if(!FIXED_STUDENTS.length){
      box.innerHTML = '<div style="font-size:13px;color:#64748b;padding:8px;">No student list configured yet.</div>';
      return;
    }

    FIXED_STUDENTS.forEach(function(name, idx){
      var status = draftMap[name] || "";
      var row = document.createElement("div");
      row.className = "spark-mam-row";

      var label = document.createElement("div");
      label.style.fontSize = "13px";
      label.style.fontWeight = "600";
      label.textContent = (idx + 1) + ". " + name + (status ? " (" + status + ")" : " (Blank)");

      var actions = document.createElement("div");
      actions.className = "spark-mam-actions";

      var pBtn = document.createElement("button");
      pBtn.type = "button";
      pBtn.textContent = "Present";
      if(status === "Present") pBtn.className = "active-present";
      pBtn.onclick = function(){
        draftMap[name] = "Present";
        renderStudentRows();
      };

      var aBtn = document.createElement("button");
      aBtn.type = "button";
      aBtn.textContent = "Absent";
      if(status === "Absent") aBtn.className = "active-absent";
      aBtn.onclick = function(){
        draftMap[name] = "Absent";
        renderStudentRows();
      };

      actions.appendChild(pBtn);
      actions.appendChild(aBtn);
      row.appendChild(label);
      row.appendChild(actions);
      box.appendChild(row);
    });
  }

  function placeMamButtonInOptions(){
    if(document.getElementById("sparkMamBtn")) return;
    var btn = document.createElement("button");
    btn.id = "sparkMamBtn";
    btn.type = "button";
    btn.textContent = "Shashikala Mam Attendance";
    btn.onclick = openMamModal;

    // Look for option/key box area first, fallback to clean container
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
        var lines = [TEACHER_NAME + " Mam Attendance (" + currentDate + ")"];
        FIXED_STUDENTS.forEach(function(name, idx){
          lines.push((idx + 1) + ". " + name + ": " + (draftMap[name] || "Blank"));
        });
        var text = lines.join("\n");
        if(navigator.clipboard && navigator.clipboard.writeText){
          navigator.clipboard.writeText(text).catch(function(){});
        }
        var msg = document.getElementById("sparkMamStatusMsg");
        if(msg) msg.textContent = "Attendance report copied.";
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
    html = html.replace("</body>", shashikala_ui + "\n</body>", 1)
else:
    html = html + shashikala_ui

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add PIN 0707 Shashikala attendance tab with fixed list and blank date support" && git push')
print("SHASHIKALA ATTENDANCE UI PUSHED! v=", ver)
