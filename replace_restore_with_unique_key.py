import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove any previously injected boxes/sections so nothing appears below questions
html = re.sub(r'<!-- SPARK_USER_RESTORE_START -->.*?<!-- SPARK_USER_RESTORE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_LEARN_PRO_START -->.*?<!-- SPARK_LEARN_PRO_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_STREAK_TIMER_START -->.*?<!-- SPARK_STREAK_TIMER_END -->', '', html, flags=re.S)

hook_code = r"""
<!-- SPARK_REPLACE_RESTORE_START -->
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

  function exportUserBackup(){
    var dump = {};
    try{
      for(var i = 0; i < localStorage.length; i++){
        var key = localStorage.key(i);
        if(key) dump[key] = localStorage.getItem(key);
      }
    }catch(e){}
    dump[UID_KEY] = getMyStudentKey();
    return btoa(unescape(encodeURIComponent(JSON.stringify(dump))));
  }

  function importUserRestore(code){
    if(!code) return false;
    try{
      var raw = decodeURIComponent(escape(atob(code.trim())));
      var obj = JSON.parse(raw);
      if(!obj || typeof obj !== "object") return false;
      Object.keys(obj).forEach(function(k){
        if(typeof obj[k] === "string"){
          localStorage.setItem(k, obj[k]);
        }
      });
      return true;
    }catch(e){
      return false;
    }
  }

  window.sparkUniqueRestoreHandler = function(ev){
    if(ev){
      ev.preventDefault();
      ev.stopPropagation();
    }
    var myKey = getMyStudentKey();
    var choice = prompt(
      "Your Unique Student Key: " + myKey + "\n\n" +
      "Type:\n" +
      "1 -> Copy Unique Key & Backup Code\n" +
      "2 -> Paste Restore Code to restore data\n" +
      "3 -> Generate a brand-new Unique Key",
      "1"
    );
    if(!choice) return;
    choice = choice.trim();

    if(choice === "1"){
      var pack = "KEY: " + myKey + "\nBACKUP: " + exportUserBackup();
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(pack).catch(function(){});
      }
      prompt("Unique Key + Backup Code copied/ready (save safely):", pack);
    } else if(choice === "2"){
      var code = prompt("Paste your Backup / Restore Code:");
      if(code && code.indexOf("BACKUP:") !== -1){
        code = code.split("BACKUP:")[1].trim();
      }
      if(importUserRestore(code)){
        alert("Restore successful! Reloading app...");
        location.reload();
      } else {
        alert("Invalid restore code!");
      }
    } else if(choice === "3"){
      var fresh = genRandomStudentKey();
      localStorage.setItem(UID_KEY, fresh);
      alert("New Unique Key generated: " + fresh);
    }
  };

  function bindExistingRestoreElements(){
    var myKey = getMyStudentKey();
    var nodes = document.querySelectorAll("button, a, [role='button'], div, span, p, label, h1, h2, h3, h4");
    nodes.forEach(function(el){
      if(el.dataset.spRestoreBound) return;
      var txt = (el.textContent || "").trim();
      if(!txt || txt.length > 80) return;
      if(/\brestore\b/i.test(txt)){
        el.dataset.spRestoreBound = "1";
        if(el.tagName === "BUTTON" || el.tagName === "A" || el.getAttribute("role") === "button"){
          el.addEventListener("click", window.sparkUniqueRestoreHandler, true);
          if(!/key/i.test(txt)){
            el.title = "Unique Key: " + myKey;
          }
        }
      }
    });
  }

  getMyStudentKey();
  bindExistingRestoreElements();
  setInterval(bindExistingRestoreElements, 1000);
})();
</script>
<!-- SPARK_REPLACE_RESTORE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", hook_code + "\n</body>", 1)
else:
    html = html + hook_code

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Attach unique student key and backup/restore to existing Restore option" && git push')
print("🔑 EXISTING RESTORE OPTION UPDATED WITH UNIQUE STUDENT KEY! v=", ver)
