import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_FIX_MAM_OPT_START -->.*?<!-- SPARK_FIX_MAM_OPT_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_LEADERBOARD_FAST_ATT_START -->.*?<!-- SPARK_LEADERBOARD_FAST_ATT_END -->', '', html, flags=re.S)

block = r"""
<!-- SPARK_LEADERBOARD_FAST_ATT_START -->
<style id="sparkFastAttCss">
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
</style>

<script>
(function(){
  function removeOldBottomButton(){
    var old = document.getElementById("sparkMamBtn");
    if(old && old.parentNode){
      old.parentNode.removeChild(old);
    }
  }

  function openFastAttendanceModal(){
    var backdrop = document.getElementById("sparkMamModalBackdrop");
    if(!backdrop) return;
    var pinBox = document.getElementById("sparkMamPinBox");
    var panel = document.getElementById("sparkMamPanel");
    var pinInput = document.getElementById("sparkMamPinInput");
    var pinErr = document.getElementById("sparkMamPinErr");
    var statusMsg = document.getElementById("sparkMamStatusMsg");

    if(pinInput) pinInput.value = "";
    if(pinErr) pinErr.textContent = "";
    if(statusMsg) statusMsg.textContent = "";
    if(pinBox) pinBox.style.display = "block";
    if(panel) panel.style.display = "none";
    backdrop.classList.add("open");
  }

  function placeFastAttendanceNextToLeaderboard(){
    removeOldBottomButton();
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

    var fastBtn = document.createElement("button");
    fastBtn.id = "sparkFastAttBtn";
    fastBtn.type = "button";
    fastBtn.textContent = "Fast Attendance";
    fastBtn.onclick = openFastAttendanceModal;

    if(lbBtn && lbBtn.parentNode){
      var parent = lbBtn.parentNode;
      parent.style.display = "flex";
      parent.style.flexWrap = "wrap";
      parent.style.alignItems = "center";
      parent.style.gap = "10px";
      if(lbBtn.nextSibling){
        parent.insertBefore(fastBtn, lbBtn.nextSibling);
      } else {
        parent.appendChild(fastBtn);
      }
    }
  }

  placeFastAttendanceNextToLeaderboard();
  setTimeout(placeFastAttendanceNextToLeaderboard, 350);
  setTimeout(placeFastAttendanceNextToLeaderboard, 1000);
  setInterval(placeFastAttendanceNextToLeaderboard, 2500);
})();
</script>
<!-- SPARK_LEADERBOARD_FAST_ATT_END -->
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

os.system('git add . && git commit -m "Place Fast Attendance button beside Leaderboard and remove bottom-left button" && git push')
print("FAST ATTENDANCE BESIDE LEADERBOARD PUSHED! v=", ver)
