import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_FIX_MAM_OPT_START -->.*?<!-- SPARK_FIX_MAM_OPT_END -->', '', html, flags=re.S)

fix_opt_block = r"""
<!-- SPARK_FIX_MAM_OPT_START -->
<style id="sparkFixMamOptCss">
  #sparkMamBtn {
    position: fixed !important;
    left: 14px !important;
    bottom: 18px !important;
    z-index: 99990 !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    padding: 9px 13px !important;
    margin: 0 !important;
    border-radius: 12px !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    cursor: pointer !important;
    border: 1px solid rgba(15, 23, 42, 0.25) !important;
    background: #0f172a !important;
    color: #ffffff !important;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.28) !important;
  }
  #sparkMamModalBackdrop.open {
    display: flex !important;
  }
</style>

<script>
(function(){
  function ensureMamButtonVisible(){
    var backdrop = document.getElementById("sparkMamModalBackdrop");
    var btn = document.getElementById("sparkMamBtn");
    if(!btn){
      btn = document.createElement("button");
      btn.id = "sparkMamBtn";
      btn.type = "button";
      btn.textContent = "Shashikala Mam";
    }
    if(btn.parentNode !== document.body && document.body){
      document.body.appendChild(btn);
    }
    btn.onclick = function(){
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
    };
  }

  ensureMamButtonVisible();
  setTimeout(ensureMamButtonVisible, 400);
  setTimeout(ensureMamButtonVisible, 1200);
  setInterval(ensureMamButtonVisible, 2500);
})();
</script>
<!-- SPARK_FIX_MAM_OPT_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", fix_opt_block + "\n</body>", 1)
else:
    html = html + fix_opt_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Ensure Shashikala Mam button is visible and opens modal reliably" && git push')
print("MAM BUTTON VISIBILITY FIXED & PUSHED! v=", ver)
