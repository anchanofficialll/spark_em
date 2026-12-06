import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_AUTO_NAME_RESTORE_START -->.*?<!-- SPARK_AUTO_NAME_RESTORE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_STUDENT_4DIGIT_AUTH_START -->.*?<!-- SPARK_STUDENT_4DIGIT_AUTH_END -->', '', html, flags=re.S)

student_auth_block = r"""
<!-- SPARK_STUDENT_4DIGIT_AUTH_START -->
<script>
(function(){
  var SHOP_KEY = "spark_em_coin_shop_v1";
  var ACCOUNTS_KEY = "spark_em_student_pin_accounts_v1";
  var ACTIVE_ACC_KEY = "spark_em_active_student_acc_v1";
  var JSONBIN_BIN_ID = "6b141adf75de94618d454e0f";
  var JSONBIN_URL = "https://api.jsonbin.io/v3/b/" + JSONBIN_BIN_ID;

  function readJson(k, fb){
    try { return JSON.parse(localStorage.getItem(k) || JSON.stringify(fb)); }
    catch(e){ return fb; }
  }

  function writeJson(k, v){
    try { localStorage.setItem(k, JSON.stringify(v)); }
    catch(e){}
  }

  function isValid4DigitPin(pin){
    return /^\d{4}$/.test(String(pin || "").trim());
  }

  function syncActiveAccountToCloud(){
    var active = readJson(ACTIVE_ACC_KEY, null);
    if(!active || !active.username || !active.pin) return;
    var norm = active.username.trim().toLowerCase();
    var shop = readJson(SHOP_KEY, {});
    var accounts = readJson(ACCOUNTS_KEY, {});
    accounts[norm] = {
      username: active.username.trim(),
      pin: active.pin,
      updatedAt: Date.now(),
      shop: shop
    };
    writeJson(ACCOUNTS_KEY, accounts);

    if(typeof fetch === "function"){
      fetch(JSONBIN_URL, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ spark_student_accounts: accounts })
      }).catch(function(){});
    }
  }

  function injectStudentPinUi(){
    var shopCard = document.getElementById("sparkShopCard");
    if(!shopCard || document.getElementById("sparkStudentPinBox")) return;

    // Remove old unauthenticated backup box if present
    var oldBackup = document.getElementById("sparkBackupBox");
    if(oldBackup && oldBackup.parentNode){
      oldBackup.parentNode.removeChild(oldBackup);
    }

    var box = document.createElement("div");
    box.id = "sparkStudentPinBox";
    box.style.cssText = "margin-top:12px;padding:12px;border-radius:12px;background:#ffffff;border:1px solid #cbd5e1;";

    var header = document.createElement("div");
    header.style.cssText = "display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;";

    var title = document.createElement("div");
    title.style.cssText = "font-size:12.5px;font-weight:800;color:#0f172a;";
    title.textContent = "Account Backup (Username + 4-Digit Password)";

    var logoutBtn = document.createElement("button");
    logoutBtn.type = "button";
    logoutBtn.textContent = "Logout";
    logoutBtn.style.cssText = "display:none;padding:4px 8px;border-radius:7px;border:1px solid #cbd5e1;background:#f8fafc;color:#334155;font-size:11px;font-weight:700;cursor:pointer;";

    header.appendChild(title);
    header.appendChild(logoutBtn);

    var tabs = document.createElement("div");
    tabs.style.cssText = "display:flex;gap:6px;margin-bottom:8px;";

    var tabLogin = document.createElement("button");
    tabLogin.type = "button";
    tabLogin.textContent = "Login";
    tabLogin.style.cssText = "flex:1;padding:6px;border-radius:8px;border:1px solid #0f172a;background:#0f172a;color:#fff;font-size:12px;font-weight:700;cursor:pointer;";

    var tabReg = document.createElement("button");
    tabReg.type = "button";
    tabReg.textContent = "Create Account";
    tabReg.style.cssText = "flex:1;padding:6px;border-radius:8px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-size:12px;font-weight:700;cursor:pointer;";

    tabs.appendChild(tabLogin);
    tabs.appendChild(tabReg);

    // Login Form
    var loginForm = document.createElement("div");
    var lUser = document.createElement("input");
    lUser.type = "text";
    lUser.placeholder = "Username";
    lUser.style.cssText = "width:100%;box-sizing:border-box;padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;margin-bottom:6px;";

    var lPin = document.createElement("input");
    lPin.type = "password";
    lPin.inputMode = "numeric";
    lPin.maxLength = 4;
    lPin.placeholder = "4-Digit Password";
    lPin.style.cssText = "width:100%;box-sizing:border-box;padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;margin-bottom:6px;";

    var lBtn = document.createElement("button");
    lBtn.type = "button";
    lBtn.textContent = "Login & Open";
    lBtn.style.cssText = "width:100%;padding:8px;border:none;border-radius:8px;background:#0f172a;color:#fff;font-size:12.5px;font-weight:700;cursor:pointer;";

    loginForm.appendChild(lUser);
    loginForm.appendChild(lPin);
    loginForm.appendChild(lBtn);

    // Register Form
    var regForm = document.createElement("div");
    regForm.style.display = "none";

    var rUser = document.createElement("input");
    rUser.type = "text";
    rUser.placeholder = "Choose Username";
    rUser.style.cssText = "width:100%;box-sizing:border-box;padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;margin-bottom:6px;";

    var rPin = document.createElement("input");
    rPin.type = "password";
    rPin.inputMode = "numeric";
    rPin.maxLength = 4;
    rPin.placeholder = "4-Digit Password (e.g. 1234)";
    rPin.style.cssText = "width:100%;box-sizing:border-box;padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;margin-bottom:6px;";

    var rPinConfirm = document.createElement("input");
    rPinConfirm.type = "password";
    rPinConfirm.inputMode = "numeric";
    rPinConfirm.maxLength = 4;
    rPinConfirm.placeholder = "Confirm 4-Digit Password";
    rPinConfirm.style.cssText = "width:100%;box-sizing:border-box;padding:8px 10px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;margin-bottom:6px;";

    var rBtn = document.createElement("button");
    rBtn.type = "button";
    rBtn.textContent = "Confirm & Open";
    rBtn.style.cssText = "width:100%;padding:8px;border:none;border-radius:8px;background:#16a34a;color:#fff;font-size:12.5px;font-weight:700;cursor:pointer;";

    regForm.appendChild(rUser);
    regForm.appendChild(rPin);
    regForm.appendChild(rPinConfirm);
    regForm.appendChild(rBtn);

    var activeBanner = document.createElement("div");
    activeBanner.style.cssText = "display:none;font-size:12px;font-weight:700;color:#15803d;padding:6px 8px;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;";

    var msg = document.createElement("div");
    msg.style.cssText = "font-size:11.5px;font-weight:700;margin-top:6px;min-height:15px;";

    function refreshAuthView(){
      var cur = readJson(ACTIVE_ACC_KEY, null);
      if(cur && cur.username){
        tabs.style.display = "none";
        loginForm.style.display = "none";
        regForm.style.display = "none";
        activeBanner.style.display = "block";
        activeBanner.textContent = "Protected & Synced: " + cur.username + " (PIN Active)";
        logoutBtn.style.display = "inline-block";
      } else {
        tabs.style.display = "flex";
        loginForm.style.display = "block";
        regForm.style.display = "none";
        activeBanner.style.display = "none";
        logoutBtn.style.display = "none";
      }
    }

    tabLogin.onclick = function(){
      tabLogin.style.background = "#0f172a";
      tabLogin.style.color = "#fff";
      tabReg.style.background = "#f1f5f9";
      tabReg.style.color = "#0f172a";
      loginForm.style.display = "block";
      regForm.style.display = "none";
      msg.textContent = "";
    };

    tabReg.onclick = function(){
      tabReg.style.background = "#0f172a";
      tabReg.style.color = "#fff";
      tabLogin.style.background = "#f1f5f9";
      tabLogin.style.color = "#0f172a";
      regForm.style.display = "block";
      loginForm.style.display = "none";
      msg.textContent = "";
    };

    logoutBtn.onclick = function(){
      try { localStorage.removeItem(ACTIVE_ACC_KEY); } catch(e){}
      msg.textContent = "";
      refreshAuthView();
    };

    rBtn.onclick = function(){
      var u = (rUser.value || "").trim();
      var p1 = (rPin.value || "").trim();
      var p2 = (rPinConfirm.value || "").trim();
      if(!u){
        msg.style.color = "#dc2626";
        msg.textContent = "Enter a username.";
        return;
      }
      if(!isValid4DigitPin(p1)){
        msg.style.color = "#dc2626";
        msg.textContent = "Password must be 4 digits (0-9).";
        return;
      }
      if(p1 !== p2){
        msg.style.color = "#dc2626";
        msg.textContent = "4-digit passwords do not match.";
        return;
      }
      var norm = u.toLowerCase();
      var accounts = readJson(ACCOUNTS_KEY, {});
      if(accounts[norm]){
        msg.style.color = "#dc2626";
        msg.textContent = "Username already taken. Use Login or choose another.";
        return;
      }
      writeJson(ACTIVE_ACC_KEY, { username: u, pin: p1 });
      syncActiveAccountToCloud();
      msg.style.color = "#15803d";
      msg.textContent = "Account created & protected!";
      refreshAuthView();
    };

    lBtn.onclick = function(){
      var u = (lUser.value || "").trim();
      var p = (lPin.value || "").trim();
      if(!u || !isValid4DigitPin(p)){
        msg.style.color = "#dc2626";
        msg.textContent = "Enter username and 4-digit password.";
        return;
      }
      var norm = u.toLowerCase();
      var localAccounts = readJson(ACCOUNTS_KEY, {});

      function completeLogin(accObj){
        if(!accObj || accObj.pin !== p){
          msg.style.color = "#dc2626";
          msg.textContent = "Wrong username or 4-digit password.";
          return;
        }
        writeJson(ACTIVE_ACC_KEY, { username: accObj.username || u, pin: p });
        if(accObj.shop && typeof accObj.shop === "object"){
          writeJson(SHOP_KEY, accObj.shop);
          var balEl = document.getElementById("sparkShopCoinBalance");
          if(balEl && typeof accObj.shop.coins === "number"){
            balEl.textContent = "Available Coins: " + accObj.shop.coins;
          }
        }
        msg.style.color = "#15803d";
        msg.textContent = "Logged in & progress restored!";
        refreshAuthView();
      }

      if(localAccounts[norm]){
        completeLogin(localAccounts[norm]);
        return;
      }

      if(typeof fetch === "function"){
        msg.style.color = "#334155";
        msg.textContent = "Checking cloud backup...";
        fetch(JSONBIN_URL + "/latest")
          .then(function(r){ return r.json(); })
          .then(function(data){
            var cloudAccs = (data && data.record && data.record.spark_student_accounts) || {};
            if(cloudAccs[norm]){
              var merged = readJson(ACCOUNTS_KEY, {});
              merged[norm] = cloudAccs[norm];
              writeJson(ACCOUNTS_KEY, merged);
              completeLogin(cloudAccs[norm]);
            } else {
              msg.style.color = "#dc2626";
              msg.textContent = "Account not found or wrong password.";
            }
          })
          .catch(function(){
            msg.style.color = "#dc2626";
            msg.textContent = "Unable to verify offline. Check internet.";
          });
      } else {
        msg.style.color = "#dc2626";
        msg.textContent = "Account not found.";
      }
    };

    box.appendChild(header);
    box.appendChild(tabs);
    box.appendChild(loginForm);
    box.appendChild(regForm);
    box.appendChild(activeBanner);
    box.appendChild(msg);
    shopCard.appendChild(box);
    refreshAuthView();
  }

  setInterval(function(){
    injectStudentPinUi();
    syncActiveAccountToCloud();
  }, 1200);
})();
</script>
<!-- SPARK_STUDENT_4DIGIT_AUTH_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", student_auth_block + "\n</body>", 1)
else:
    html = html + student_auth_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add username and 4-digit password with confirm and login for student coin protection" && git push')
print("STUDENT 4-DIGIT PASSWORD AUTH PUSHED! v=", ver)
