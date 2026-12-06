import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_AUTH_FLOW_START -->.*?<!-- SPARK_AUTH_FLOW_END -->', '', html, flags=re.S)

auth_block = r"""
<!-- SPARK_AUTH_FLOW_START -->
<style id="sparkAuthModalCss">
  .sp-auth-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(2, 6, 23, 0.78);
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 99999;
    padding: 16px;
  }
  .sp-auth-backdrop.open {
    display: flex;
  }
  .sp-auth-card {
    width: 100%;
    max-width: 390px;
    background: #0f172a;
    color: #f8fafc;
    border: 1.5px solid #38bdf8;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 20px 45px rgba(0, 0, 0, 0.55);
  }
  .sp-auth-tabs {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 14px;
  }
  .sp-auth-tab {
    padding: 9px;
    border-radius: 10px;
    border: 1px solid #334155;
    background: #1e293b;
    color: #cbd5e1;
    font-weight: 800;
    font-size: 13px;
    cursor: pointer;
  }
  .sp-auth-tab.active {
    background: #2563eb;
    color: #ffffff;
    border-color: #60a5fa;
  }
  .sp-auth-field {
    margin-bottom: 10px;
  }
  .sp-auth-field label {
    display: block;
    font-size: 12px;
    font-weight: 700;
    color: #cbd5e1;
    margin-bottom: 4px;
  }
  .sp-auth-field input {
    width: 100%;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid #475569;
    background: #1e293b;
    color: #ffffff;
    font-size: 13px;
    box-sizing: border-box;
  }
  .sp-auth-actions {
    display: flex;
    gap: 8px;
    margin-top: 12px;
  }
  .sp-auth-submit {
    flex: 1;
    padding: 10px 14px;
    border: none;
    border-radius: 10px;
    background: #16a34a;
    color: #ffffff;
    font-weight: 800;
    font-size: 13px;
    cursor: pointer;
  }
  .sp-auth-close {
    padding: 10px 12px;
    border: none;
    border-radius: 10px;
    background: #334155;
    color: #f8fafc;
    font-weight: 700;
    font-size: 13px;
    cursor: pointer;
  }
  .sp-auth-msg {
    margin-top: 10px;
    font-size: 12px;
    font-weight: 700;
    color: #fde047;
    min-height: 16px;
  }
</style>

<div id="spAuthModal" class="sp-auth-backdrop" role="dialog" aria-modal="true">
  <div class="sp-auth-card">
    <div class="sp-auth-tabs">
      <button type="button" id="spTabLogin" class="sp-auth-tab active" onclick="sparkSwitchAuthTab('login')">Login</button>
      <button type="button" id="spTabSignup" class="sp-auth-tab" onclick="sparkSwitchAuthTab('signup')">Sign Up</button>
    </div>

    <div id="spSignupNameWrap" class="sp-auth-field" style="display:none;">
      <label for="spAuthName">Full Name</label>
      <input id="spAuthName" type="text" placeholder="e.g. Karthik Rao" autocomplete="name" />
    </div>

    <div class="sp-auth-field">
      <label for="spAuthUser">Username / Student ID</label>
      <input id="spAuthUser" type="text" placeholder="e.g. karthik_em07" autocomplete="username" />
    </div>

    <div class="sp-auth-field">
      <label for="spAuthPass">Password / PIN</label>
      <input id="spAuthPass" type="password" placeholder="Enter password" autocomplete="current-password" />
    </div>

    <div class="sp-auth-actions">
      <button type="button" id="spAuthSubmitBtn" class="sp-auth-submit" onclick="sparkSubmitAuth()">Login</button>
      <button type="button" class="sp-auth-close" onclick="sparkCloseAuthModal()">Close</button>
    </div>

    <div id="spAuthMsg" class="sp-auth-msg"></div>
  </div>
</div>

<script>
(function(){
  var USERS_KEY = "spark_em_users_db_v1";
  var SESSION_KEY = "spark_em_active_session_v1";
  var mode = "login";

  function simpleHash(str){
    var h = 2166136261;
    for(var i = 0; i < str.length; i++){
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return "h_" + (h >>> 0).toString(16);
  }

  function getUsers(){
    try{
      var raw = localStorage.getItem(USERS_KEY);
      var obj = raw ? JSON.parse(raw) : {};
      return (obj && typeof obj === "object") ? obj : {};
    }catch(e){
      return {};
    }
  }

  function saveUsers(obj){
    try{ localStorage.setItem(USERS_KEY, JSON.stringify(obj)); }catch(e){}
  }

  function setActiveUser(userObj){
    try{
      localStorage.setItem(SESSION_KEY, JSON.stringify({
        username: userObj.username,
        name: userObj.name,
        loggedInAt: Date.now()
      }));
      // Sync commonly used name/user keys so existing app parts recognize user
      localStorage.setItem("spark_student_name", userObj.name);
      localStorage.setItem("studentName", userObj.name);
      localStorage.setItem("spark_student_username", userObj.username);
    }catch(e){}
    applySessionToInputs(userObj);
  }

  window.sparkGetCurrentUser = function(){
    try{
      var raw = localStorage.getItem(SESSION_KEY);
      return raw ? JSON.parse(raw) : null;
    }catch(e){
      return null;
    }
  };

  window.sparkLogoutUser = function(){
    try{ localStorage.removeItem(SESSION_KEY); }catch(e){}
    sparkOpenAuthModal("login");
  };

  window.sparkSwitchAuthTab = function(nextMode){
    mode = (nextMode === "signup") ? "signup" : "login";
    var isSignup = (mode === "signup");
    document.getElementById("spTabLogin").classList.toggle("active", !isSignup);
    document.getElementById("spTabSignup").classList.toggle("active", isSignup);
    document.getElementById("spSignupNameWrap").style.display = isSignup ? "block" : "none";
    document.getElementById("spAuthSubmitBtn").textContent = isSignup ? "Create Account" : "Login";
    document.getElementById("spAuthMsg").textContent = "";
  };

  window.sparkOpenAuthModal = function(initialMode){
    sparkSwitchAuthTab(initialMode || "login");
    var u = window.sparkGetCurrentUser();
    if(u && u.username){
      document.getElementById("spAuthUser").value = u.username;
    }
    var m = document.getElementById("spAuthModal");
    if(m) m.classList.add("open");
  };

  window.sparkCloseAuthModal = function(){
    var m = document.getElementById("spAuthModal");
    if(m) m.classList.remove("open");
  };

  window.sparkSubmitAuth = function(){
    var nameEl = document.getElementById("spAuthName");
    var userEl = document.getElementById("spAuthUser");
    var passEl = document.getElementById("spAuthPass");
    var msgEl = document.getElementById("spAuthMsg");

    var username = (userEl.value || "").trim().toLowerCase();
    var password = (passEl.value || "").trim();
    var fullName = (nameEl.value || "").trim();

    if(!username || !password){
      msgEl.textContent = "Username and password are required.";
      return;
    }
    if(password.length < 3){
      msgEl.textContent = "Password must be at least 3 characters.";
      return;
    }

    var users = getUsers();
    var passHash = simpleHash(username + "::" + password);

    if(mode === "signup"){
      if(users[username]){
        msgEl.textContent = "Username already exists. Switch to Login.";
        return;
      }
      var finalName = fullName || username;
      users[username] = {
        username: username,
        name: finalName,
        passHash: passHash,
        createdAt: Date.now()
      };
      saveUsers(users);
      setActiveUser(users[username]);
      msgEl.textContent = "Account created! Welcome, " + finalName;
      setTimeout(function(){
        sparkCloseAuthModal();
        location.reload();
      }, 500);
    } else {
      var found = users[username];
      if(!found || found.passHash !== passHash){
        msgEl.textContent = "Invalid username or password.";
        return;
      }
      setActiveUser(found);
      msgEl.textContent = "Logged in as " + found.name;
      setTimeout(function(){
        sparkCloseAuthModal();
        location.reload();
      }, 400);
    }
  };

  function applySessionToInputs(userObj){
    if(!userObj) return;
    var inputs = document.querySelectorAll("input");
    inputs.forEach(function(inp){
      var ph = ((inp.getAttribute("placeholder") || "") + " " + (inp.name || "") + " " + (inp.id || "")).toLowerCase();
      if(ph.indexOf("name") !== -1 && !inp.value){
        inp.value = userObj.name;
        inp.dispatchEvent(new Event("input", {bubbles:true}));
      }
    });
  }

  function hookAuthTriggers(){
    var els = document.querySelectorAll("button, a, [role='button'], span, div");
    els.forEach(function(el){
      if(el.id && el.id.indexOf("spAuth") === 0) return;
      if(el.dataset.spAuthHooked) return;
      var txt = ((el.textContent || "") + " " + (el.getAttribute("placeholder") || "")).trim().toLowerCase();
      if(!txt || txt.length > 50) return;
      if(/\b(login|sign\s*up|signup|account|secret\s*key)\b/.test(txt)){
        el.dataset.spAuthHooked = "1";
        el.style.cursor = "pointer";
        el.addEventListener("click", function(ev){
          ev.preventDefault();
          ev.stopPropagation();
          var targetMode = /sign\s*up|signup/.test(txt) ? "signup" : "login";
          sparkOpenAuthModal(targetMode);
        }, true);
      }
    });
  }

  var active = window.sparkGetCurrentUser();
  if(active) applySessionToInputs(active);
  hookAuthTriggers();
  setInterval(hookAuthTriggers, 1200);
})();
</script>
<!-- SPARK_AUTH_FLOW_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", auth_block + "\n</body>", 1)
else:
    html = html + auth_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add student Sign Up and Login flow via live_app.js" && git push')
print("🔐 SIGN UP + LOGIN FLOW LIVE PUSHED! v=", ver)
