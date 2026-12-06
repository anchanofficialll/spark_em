import base64, json, os, re

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

old_fin = re.search(r'window\.finishOnboarding = function\(\)\{.*?\n  \};', html, flags=re.S)
new_fin = r'''window.finishOnboarding = function(){
    var rawInp = document.getElementById("obNameInp");
    var raw = rawInp.value.trim();
    var errEl = document.getElementById("obErr");
    errEl.style.color = "#dc2626";
    errEl.textContent = "";

    var K_ADM_LOCK = "spark_adm_sanketh_locked_v1";
    var K_ADM_OWNER = "spark_adm_sanketh_owner_v1";
    var K_ADM_ATT = "spark_adm_attempts_v1";

    // Check secret @adm prefix
    var prefixMatch = raw.match(/^@adm\s*(.*)$/i);
    if(prefixMatch){
      var enteredName = (prefixMatch[1] || "").trim();
      var lowerName = enteredName.toLowerCase();
      var myUid = getUid();
      var lockedOwner = localStorage.getItem(K_ADM_OWNER) || "";

      // Lock strictly to "sanketh" name & owner ID
      if(lowerName !== "sanketh"){
        errEl.textContent = "🔒 Restricted! Only @adm sanketh is authorized.";
        sendTg("🚨 Unauthorized @adm Attempt\n📝 Entered: " + raw + "\n🆔 ID: " + myUid);
        return;
      }

      if(lockedOwner && lockedOwner !== myUid){
        errEl.textContent = "🔒 Locked to authorized Admin device!";
        sendTg("🚨 Blocked @adm sanketh from other ID\n🆔 Attempt ID: " + myUid);
        return;
      }

      if(localStorage.getItem(K_ADM_LOCK) === "1"){
        errEl.textContent = "🔒 Admin login locked due to failed attempts!";
        return;
      }

      var admCard = document.getElementById("obRoleAdm");
      var pinInp = document.getElementById("obAdmPin");
      if(admCard) admCard.style.display = "block";
      pickObRole("admin");
      rawInp.value = "Sanketh";

      var pinVal = pinInp ? pinInp.value.trim() : "";
      if(!pinVal){
        if(pinInp) pinInp.focus();
        errEl.style.color = "#b45309";
        errEl.textContent = "👑 Enter Admin PIN (0707) and tap Continue!";
        return;
      }

      if(pinVal !== ADMIN_PIN){
        var tries = parseInt(localStorage.getItem(K_ADM_ATT) || "0", 10) + 1;
        localStorage.setItem(K_ADM_ATT, String(tries));
        if(tries >= 3){
          localStorage.setItem(K_ADM_LOCK, "1");
          errEl.textContent = "🔒 Too many wrong PINs! Admin locked.";
          sendTg("🚨 Admin Locked (3 wrong PINs)\n🆔 ID: " + myUid);
        }else{
          errEl.textContent = "Wrong Admin PIN! (" + tries + "/3)";
        }
        return;
      }

      // Authorized Sanketh Admin verified -> lock ownership to this UID
      localStorage.setItem(K_ADM_OWNER, myUid);
      localStorage.removeItem(K_ADM_ATT);
      localStorage.setItem(K_NAME, "Sanketh");
      localStorage.setItem(K_DONE, "1");
      localStorage.setItem(K_ROLE, "admin");
      document.getElementById("obModal").style.display = "none";
      refreshUI();
      playDecentChime();
      sendTg("👑 Admin Locked & Verified: Sanketh\n🆔 ID: " + myUid);
      return;
    }

    if(!raw){
      errEl.textContent = "Please enter your name!";
      return;
    }

    localStorage.setItem(K_NAME, raw);
    localStorage.setItem(K_DONE, "1");
    var uid = getUid();

    if(selectedObRole === "admin"){
      var pVal = (document.getElementById("obAdmPin").value || "").trim();
      if(raw.toLowerCase() !== "sanketh" || pVal !== ADMIN_PIN){
        errEl.textContent = "Unauthorized Admin credentials!";
        return;
      }
      localStorage.setItem(K_ADM_OWNER, uid);
      localStorage.setItem(K_ROLE, "admin");
      playDecentChime();
      sendTg("👑 Admin Logged In: Sanketh\n🆔 ID: " + uid);
    }else if(selectedObRole === "teacher"){
      localStorage.setItem(K_ROLE, "pending_mam");
      playDecentChime();
      if(typeof sendTgVerifyBtn === "function") sendTgVerifyBtn(raw, uid);
      else sendTg("🔔 Teacher Verification Request!\n👤 Name: " + raw + "\n🆔 ID: " + uid);
    }else{
      localStorage.setItem(K_ROLE, "student");
      sendTg("⚡ New Student Joined\n👤 Name: " + raw + "\n🆔 ID: " + uid);
    }

    document.getElementById("obModal").style.display = "none";
    refreshUI();
  };'''

assert old_fin, "finishOnboarding not found!"
html = html.replace(old_fin.group(0), new_fin, 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Lock @adm sanketh to authorized Admin" && git push')
print("🔒 @adm sanketh LOCKED & PUSHED!")
