import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove previous auth block to replace cleanly
html = re.sub(r'<!-- SPARK_AUTH_FLOW_START -->.*?<!-- SPARK_AUTH_FLOW_END -->', '', html, flags=re.S)

auth_block = r"""
<!-- SPARK_AUTH_FLOW_START -->
<style id="sparkAuthModalCss">
  .sp-auth-backdrop {
    position: fixed;
    inset: 0;
    background: #020617;
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 2147483647;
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
    border: 2px solid #38bdf8;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 24px 50px rgba(0, 0, 0, 0.8);
  }
  .sp-auth-brand {
    text-align: center;
    margin-bottom: 14px;
  }
  .sp-auth-brand h2 {
    margin: 0 0 4px;
    font-size: 21px;
    font-weight: 900;
    color: #38bdf8;
  }
  .sp-auth-brand p {
    margin: 0;
    font-size: 12px;
    color: #94a3b8;
  }
  .sp-auth-tabs {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 14px;
  }
  .sp-auth-tab {
    padding: 10px;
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
    padding: 11px 12px;
    border-radius: 10px;
    border: 1px solid #475569;
    background: #1e293b;
    color: #ffffff;
    font-size: 14px;
    box-sizing: border-box;
  }
  .sp-auth-submit {
    width: 100%;
    margin-top: 10px;
    padding: 12px 14px;
    border: none;
    border-radius: 12px;
    background: #16a34a;
    color: #ffffff;
    font-weight: 900;
    font-size: 14px;
    cursor: pointer;
  }
  .sp-auth-msg {
    margin-top: 10px;
    font-size: 12px;
    font-weight: 700;
    color: #fde047;
    text-align: center;
    min-height: 16px;
  }
  .sp-user-pill {
    position: fixed;
    top: 10px;
    right: 10px;
    z-index: 99990;
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #38bdf8;
    border-radius: 999px;
    padding: 5px 11px;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
  }
</style>

<div id="spAuthModal" class="sp-auth-backdrop" role="dialog" aria-modal="true">
  <div class="sp-auth-card">
    <div class="sp-auth-brand">
      <h2>⚡ SPARK EM</h2>
      <p>Student Sign Up / Login</p>
    </div>

    <div class="sp-auth-tabs">
      <button type="button" id="spTabSignup" class="sp-auth-tab active" onclick="sparkSwitchAuthTab('signup')">Sign Up</button>
      <button type="button" id="spTabLogin" class="sp-auth-tab" onclick="sparkSwitchAuthTab('login')">Login</button>
    </div>

    <div id="spSignupNameWrap" class="sp-auth-field">
      <label for="spAuthName">Student Name</label>
      <input id="spAuthName" type="text" placeholder="Enter your full name" autocomplete="name" />
    </div>

    <div class="sp-auth-field">
      <label for="spAuthUser">Username / Roll ID</label>
      <input id="spAuthUser" type="text" placeholder="e.g. rahul_em" autocomplete="username" />
    </div>

    <div class="sp-auth-field">
      <label for="spAuthPass">Password / PIN</label>
      <input id="spAuthPass" type="password" placeholder="Create or enter PIN" autocomplete="current-password" />
    </div>

    <button type="button" id="spAuthSubmitBtn" class="sp-auth-submit" onclick="sparkSubmitAuth()">Create Account & Enter</button>
    <div id="spAuthMsg" class="sp-auth-msg"></div>
  </div>
</div>

<script>
(function(){
  var USERS_KEY = "spark_em_users_db_v1";
  var SESSION_KEY = "spark_em_active_session_v1";
  var mode = "signup";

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

  function hideOldWelcomeScreen(){
    var nodes = document.querySelectorAll("div, section, modal, dialog, aside");
    nodes.forEach(function(el){
      if(!el || el.id === "spAuthModal" || el.closest("#spAuthModal")) return;
      var txt = (el.innerText || "").toLowerCase();
      if(!txt || txt.length > 600) return;
      if(txt.indexOf("welcome to spark") !== -1){
        el.style.setProperty("display", "none", "important");
        el.style.setProperty("visibility", "hidden", "important");
      }
    });
  }

  function syncLegacyKeys(userObj){
    try{
      if(userObj){
        localStorage.setItem("spark_student_name", userObj.name);
        localStorage.setItem("studentName", userObj.name);
        localStorage.setItem("spark_student_username", userObj.username);
        localStorage.setItem("spark_user_name", userObj.name);
      } else {
        localStorage.removeItem("spark_student_name");
        localStorage.removeItem("studentName");
        localStorage.removeItem("spark_student_username");
        localStorage.removeItem("spark_user_name");
      }
    }catch(e){}
  }

  function setActiveUser(userObj){
    try{
      localStorage.setItem(SESSION_KEY, JSON.stringify({
        username: userObj.username,
        name: userObj.name,
        loggedInAt: Date.now()
      }));
    }catch(e){}
    syncLegacyKeys(userObj);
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
    if(confirm("Logout from current account?")){
      try{ localStorage.removeItem(SESSION_KEY); }catch(e){}
      syncLegacyKeys(null);
      hideOldWelcomeScreen();
      var pill = document.getElementById("spUserPill");
      if(pill) pill.remove();
      var hasExistingUsers = Object.keys(getUsers()).length > 0;
      sparkSwitchAuthTab(hasExistingUsers ? "login" : "signup");
      document.getElementById("spAuthPass").value = "";
      document.getElementById("spAuthModal").classList.add("open");
    }
  };

  window.sparkSwitchAuthTab = function(nextMode){
    mode = (nextMode === "login") ? "login" : "signup";
    var isSignup = (mode === "signup");
    document.getElementById("spTabSignup").classList.toggle("active", isSignup);
    document.getElementById("spTabLogin").classList.toggle("active", !isSignup);
    document.getElementById("spSignupNameWrap").style.display = isSignup ? "block" : "none";
    document.getElementById("spAuthSubmitBtn").textContent = isSignup ? "Create Account & Enter" : "Login & Enter";
    document.getElementById("spAuthMsg").textContent = "";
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
      msgEl.textContent = "Username and Password/PIN enter madi.";
      return;
    }
    if(password.length < 3){
      msgEl.textContent = "Password/PIN minimum 3 characters irbeku.";
      return;
    }

    var users = getUsers();
    var passHash = simpleHash(username + "::" + password);

    if(mode === "signup"){
      if(users[username]){
        msgEl.textContent = "Ee username already ide — Login tab select madi.";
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
      hideOldWelcomeScreen();
      document.getElementById("spAuthModal").classList.remove("open");
      renderUserPill(users[username]);
    } else {
      var found = users[username];
      if(!found || found.passHash !== passHash){
        msgEl.textContent = "Wrong username or password!";
        return;
      }
      setActiveUser(found);
      hideOldWelcomeScreen();
      document.getElementById("spAuthModal").classList.remove("open");
      renderUserPill(found);
    }
  };

  function renderUserPill(userObj){
    var pill = document.getElementById("spUserPill");
    if(!pill){
      pill = document.createElement("button");
      pill.id = "spUserPill";
      pill.type = "button";
      pill.className = "sp-user-pill";
      pill.onclick = window.sparkLogoutUser;
      document.body.appendChild(pill);
    }
    pill.textContent = "👤 " + (userObj.name || userObj.username) + " (Logout)";
  }

  function bootAuthGate(){
    hideOldWelcomeScreen();
    var current = window.sparkGetCurrentUser();
    var modal = document.getElementById("spAuthModal");
    if(!current){
      var hasExistingUsers = Object.keys(getUsers()).length > 0;
      sparkSwitchAuthTab(hasExistingUsers ? "login" : "signup");
      if(modal) modal.classList.add("open");
    } else {
      syncLegacyKeys(current);
      if(modal) modal.classList.remove("open");
      renderUserPill(current);
    }
  }

  bootAuthGate();
  setInterval(hideOldWelcomeScreen, 400);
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

os.system('git add . && git commit -m "Replace Welcome to SPARK screen with Sign Up / Login page" && git push')
print("✅ OLD WELCOME SCREEN REPLACED WITH SIGN UP / LOGIN! v=", ver)
