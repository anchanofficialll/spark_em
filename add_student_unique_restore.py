import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_USER_RESTORE_START -->.*?<!-- SPARK_USER_RESTORE_END -->', '', html, flags=re.S)

restore_block = r"""
<!-- SPARK_USER_RESTORE_START -->
<style id="sparkUserRestoreCss">
  .sp-restore-box {
    background: #111827;
    border: 1.5px solid #22c55e;
    border-radius: 14px;
    padding: 12px 14px;
    margin: 10px 0 14px;
    color: #f9fafb;
    font-size: 12px;
  }
  .sp-restore-title {
    font-weight: 800;
    font-size: 13px;
    color: #4ade80;
    margin-bottom: 6px;
  }
  .sp-key-pill {
    display: inline-block;
    background: #1f2937;
    border: 1px dashed #60a5fa;
    color: #93c5fd;
    padding: 6px 10px;
    border-radius: 8px;
    font-family: monospace;
    font-size: 12px;
    font-weight: 700;
    margin: 4px 0 8px;
    word-break: break-all;
  }
  .sp-restore-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 6px;
  }
  .sp-r-btn {
    border: none;
    border-radius: 8px;
    padding: 7px 11px;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
    color: #ffffff;
  }
  .sp-r-copy { background: #2563eb; }
  .sp-r-exp  { background: #059669; }
  .sp-r-imp  { background: #d97706; }
  .sp-r-msg  {
    margin-top: 8px;
    font-size: 11px;
    font-weight: 700;
    color: #fde047;
    min-height: 16px;
  }
</style>

<script>
(function(){
  var UID_KEY = "spark_em_unique_student_key_v1";

  function genRandomStudentKey(){
    var chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
    var bytes = new Uint8Array(12);
    if(window.crypto && window.crypto.getRandomValues){
      window.crypto.getRandomValues(bytes);
    } else {
      for(var i = 0; i < bytes.length; i++){
        bytes[i] = Math.floor(Math.random() * 256);
      }
    }
    var out = "";
    for(var j = 0; j < bytes.length; j++){
      out += chars[bytes[j] % chars.length];
    }
    return "SPK-" + out.slice(0,4) + "-" + out.slice(4,8) + "-" + out.slice(8,12);
  }

  function getMyStudentKey(){
    var k = "";
    try{ k = localStorage.getItem(UID_KEY) || ""; }catch(e){}
    if(!k){
      k = genRandomStudentKey();
      try{ localStorage.setItem(UID_KEY, k); }catch(e){}
    }
    return k;
  }

  function collectAppState(){
    var data = {};
    try{
      for(var i = 0; i < localStorage.length; i++){
        var key = localStorage.key(i);
        if(key && (key.indexOf("spark") !== -1 || key.indexOf("em_") !== -1 || key.indexOf("iti") !== -1)){
          data[key] = localStorage.getItem(key);
        }
      }
    }catch(e){}
    data[UID_KEY] = getMyStudentKey();
    return JSON.stringify(data);
  }

  window.sparkCopyStudentKey = function(){
    var k = getMyStudentKey();
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(k).catch(function(){});
    }
    prompt("Your Unique Student Key (save safely):", k);
  };

  window.sparkExportBackup = function(){
    var raw = collectAppState();
    var encoded = btoa(unescape(encodeURIComponent(raw)));
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(encoded).catch(function(){});
    }
    prompt("Copy & save this Restore Code (for reinstall / new phone):", encoded);
  };

  window.sparkImportRestore = function(){
    var code = prompt("Paste your Restore Code here:");
    if(!code) return;
    try{
      var jsonStr = decodeURIComponent(escape(atob(code.trim())));
      var parsed = JSON.parse(jsonStr);
      if(!parsed || typeof parsed !== "object") throw new Error("Invalid");
      Object.keys(parsed).forEach(function(k){
        if(typeof parsed[k] === "string"){
          localStorage.setItem(k, parsed[k]);
        }
      });
      renderRestorePanel("✅ Restore complete! Reloading...");
      setTimeout(function(){ location.reload(); }, 700);
    }catch(err){
      renderRestorePanel("❌ Invalid restore code. Check and try again.");
    }
  };

  function renderRestorePanel(statusText){
    var keyVal = getMyStudentKey();
    var box = document.getElementById("spUserRestoreBox");
    if(!box){
      box = document.createElement("div");
      box.id = "spUserRestoreBox";
      box.className = "sp-restore-box";
      document.body.appendChild(box);
    }
    box.innerHTML =
      '<div class="sp-restore-title">🔑 Student Unique Key & Self-Restore</div>' +
      '<div>Your Personal Key:</div>' +
      '<div class="sp-key-pill" id="spStudentKeyVal">' + keyVal + '</div>' +
      '<div class="sp-restore-actions">' +
        '<button type="button" class="sp-r-btn sp-r-copy" onclick="sparkCopyStudentKey()">Copy Key</button>' +
        '<button type="button" class="sp-r-btn sp-r-exp" onclick="sparkExportBackup()">Backup Code</button>' +
        '<button type="button" class="sp-r-btn sp-r-imp" onclick="sparkImportRestore()">Restore Code</button>' +
      '</div>' +
      '<div class="sp-r-msg" id="spRestoreMsg">' + (statusText || "") + '</div>';
  }

  renderRestorePanel("");
  setInterval(function(){
    if(!document.getElementById("spUserRestoreBox")) renderRestorePanel("");
  }, 1500);
})();
</script>
<!-- SPARK_USER_RESTORE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", restore_block + "\n</body>", 1)
else:
    html = html + restore_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add per-student unique key and self-restore backup" && git push')
print("🔑 PER-STUDENT UNIQUE KEY + SELF-RESTORE LIVE PUSHED! v=", ver)
