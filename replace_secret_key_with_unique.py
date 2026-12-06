import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Clean previous injected blocks
html = re.sub(r'<!-- SPARK_REPLACE_RESTORE_START -->.*?<!-- SPARK_REPLACE_RESTORE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_USER_RESTORE_START -->.*?<!-- SPARK_USER_RESTORE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_LEARN_PRO_START -->.*?<!-- SPARK_LEARN_PRO_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_STREAK_TIMER_START -->.*?<!-- SPARK_STREAK_TIMER_END -->', '', html, flags=re.S)

secret_hook = r"""
<!-- SPARK_SECRET_KEY_HOOK_START -->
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

  window.sparkSecretKeyAction = function(ev){
    if(ev){
      ev.preventDefault();
      ev.stopPropagation();
    }
    var myKey = getMyStudentKey();
    var choice = prompt(
      "Unique Secret Key: " + myKey + "\n\n" +
      "1 -> Copy Key & Backup Code\n" +
      "2 -> Paste Backup Code & Restore Data\n" +
      "3 -> Generate New Unique Key",
      "1"
    );
    if(!choice) return;
    choice = choice.trim();

    if(choice === "1"){
      var pack = "KEY: " + myKey + "\nBACKUP: " + exportUserBackup();
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(pack).catch(function(){});
      }
      prompt("Unique Key + Backup Code (save safely):", pack);
    } else if(choice === "2"){
      var code = prompt("Paste Backup Code to restore:");
      if(code && code.indexOf("BACKUP:") !== -1){
        code = code.split("BACKUP:")[1].trim();
      }
      if(importUserRestore(code)){
        alert("Restored successfully! Reloading...");
        location.reload();
      } else {
        alert("Invalid backup code!");
      }
    } else if(choice === "3"){
      var fresh = genRandomStudentKey();
      localStorage.setItem(UID_KEY, fresh);
      bindSecretKeyTargets();
      alert("New Unique Key: " + fresh);
    }
  };

  function bindSecretKeyTargets(){
    var myKey = getMyStudentKey();
    var els = document.querySelectorAll("button, a, input, span, label, div, p, h1, h2, h3, h4");
    els.forEach(function(el){
      var txt = (el.textContent || "").trim();
      var ph = (el.getAttribute && el.getAttribute("placeholder")) || "";
      var idn = ((el.id || "") + " " + (el.className || "")).toLowerCase();
      var isSecret = /secret\s*key/i.test(txt) || /secret\s*key/i.test(ph) || /secret[-_]?key/i.test(idn);

      if(isSecret){
        if(el.tagName === "INPUT"){
          if(el.value !== myKey){
            el.value = myKey;
            el.dispatchEvent(new Event("input", {bubbles:true}));
            el.dispatchEvent(new Event("change", {bubbles:true}));
          }
        } else if(el.children.length === 0){
          if(/secret\s*key/i.test(txt) && txt.indexOf("SPK-") === -1){
            el.textContent = "Secret Key: " + myKey;
          }
        }
        if(!el.dataset.spSecretBound){
          el.dataset.spSecretBound = "1";
          el.style.cursor = "pointer";
          el.addEventListener("click", window.sparkSecretKeyAction, true);
        }
      }
    });
  }

  getMyStudentKey();
  bindSecretKeyTargets();
  setInterval(bindSecretKeyTargets, 1000);
})();
</script>
<!-- SPARK_SECRET_KEY_HOOK_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", secret_hook + "\n</body>", 1)
else:
    html = html + secret_hook

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Attach per-student unique key to Secret Key option" && git push')
print("🔐 SECRET KEY UPDATED WITH PER-STUDENT UNIQUE KEY! v=", ver)
