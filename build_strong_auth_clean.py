import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Clean previous auth & logout fix blocks to avoid any conflict
html = re.sub(r'<!-- SPARK_AUTH_FLOW_START -->.*?<!-- SPARK_AUTH_FLOW_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_FORCE_LOGOUT_FIX_START -->.*?<!-- SPARK_FORCE_LOGOUT_FIX_END -->', '', html, flags=re.S)

strong_auth_block = r"""
<!-- SPARK_AUTH_FLOW_START -->
<style id="sparkStrongAuthCss">
  #spAuthModal {
    position: fixed;
    inset: 0;
    background: #020617;
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 2147483647;
    padding: 16px;
    pointer-events: auto;
    touch-action: manipulation;
  }
  #spAuthModal.open {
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
    box-shadow: 0 24px 50px rgba(0, 0, 0, 0.85);
    pointer-events: auto;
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
    padding: 11px;
    border-radius: 10px;
    border: 1px solid #334155;
    background: #1e293b;
    color: #cbd5e1;
    font-weight: 800;
    font-size: 13px;
    cursor: pointer;
    pointer-events: auto;
    touch-action: manipulation;
  }
  .sp-auth-tab.active {
    background: #2563eb;
    color: #ffffff;
    border-color: #60a5fa;
  }
  .sp-auth-field {
    margin-bottom: 11px;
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
    pointer-events: auto;
  }
  #spAuthSubmitBtn {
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
    pointer-events: auto;
    touch-action: manipulation;
  }
  #spAuthMsg {
    margin-top: 10px;
    font-size: 12px;
    font-weight: 700;
    color: #fde047;
    text-align: center;
    min-height: 18px;
  }
  #spUserPill {
    position: fixed;
    top: 10px;
    right: 10px;
    z-index: 2147483640;
    background: #1e293b;
    color: #f8fafc;
    border: 1.5px solid #38bdf8;
    border-radius: 999px;
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
    pointer-events: auto;
    touch-action: manipulation;
  }
</style>

<div id="spAuthModal" role="dialog" aria-modal="true">
  <div class="sp-auth-card">
    <div class="sp-auth-brand">
      <h2>SPARK EM</h2>
      <p>Secure Student Sign Up & Login</p>
    </div>

    <div class="sp-auth-tabs">
      <button type="button" id="spTabSignup" class="sp-auth-tab active">Sign Up</button>
      <button type="button" id="spTabLogin" class="sp-auth-tab">Login</button>
    </div>

    <div id="spSignupNameWrap" class="sp-auth-field">
      <label for="spAuthName">Student Name</label>
      <input id="spAuthName" type="text" placeholder="Enter full name" autocomplete="name" />
    </div>

    <div class="sp-auth-field">
      <label for="spAuthUser">Username</label>
      <input id="spAuthUser" type="text" placeholder="e.g. student_01" autocomplete="username" />
    </div>

    <div class="sp-auth-field">
      <label for="spAuthPass">Password / PIN (min 4 chars)</label>
      <input id="spAuthPass" type="password" placeholder="Enter password or PIN" autocomplete="current-password" />
    </div>

    <button type="button" id="spAuthSubmitBtn">Create Account</button>
    <div id="spAuthMsg"></div>
  </div>
</div>

<script>
(function(){
  var USERS_KEY = "spark_em_sec_users_v2";
  var SESSION_KEY = "spark_em_sec_session_v2";
  var LOCK_KEY = "spark_em_sec_lock_v2";
  var authMode = "signup";
  var isSubmitting = false;

  function genSaltHex(){
    var arr = new Uint8Array(16);
    if(window.crypto && window.crypto.getRandomValues){
      window.crypto.getRandomValues(arr);
    } else {
      for(var i = 0; i < arr.length; i++){
        arr[i] = (Math.floor(Math.random() * 256) + i * 17) & 255;
      }
    }
    return Array.from(arr).map(function(b){ return b.toString(16).padStart(2, "0"); }).join("");
  }

  function genTokenHex(){
    return genSaltHex() + genSaltHex();
  }

  async function derivePasswordHash(password, salt, username){
    var payload = username + ":" + salt + ":" + password;
    if(window.crypto && window.crypto.subtle && window.TextEncoder){
      var enc = new TextEncoder();
      var digest = payload;
      for(var r = 0; r < 3; r++){
        var buf = await window.crypto.subtle.digest("SHA-256", enc.encode(digest + ":" + r));
        var bytes = new Uint8Array(buf);
        digest = Array.from(bytes).map(function(b){ return b.toString(16).padStart(2, "0"); }).join("");
      }
      return "sha256_3r$" + digest;
    }
    // Fallback deterministic salted digest if SubtleCrypto unavailable
    var h1 = 2166136261, h2 = 0x811c9dc5;
    for(var i = 0; i < payload.length; i++){
      var c = payload.charCodeAt(i);
      h1 ^= c; h1 = Math.imul(h1, 16777619);
      h2 ^= (c + i); h2 = Math.imul(h2, 0x01000193);
    }
    return "fnv2$" + (h1 >>> 0).toString(16) + (h2 >>> 0).toString(16);
  }

  function readJson(key, fallback){
    try{
      var raw = localStorage.getItem(key);
      if(!raw) return fallback;
      var parsed = JSON.parse(raw);
      return (parsed !== null && parsed !== undefined) ? parsed : fallback;
    }catch(e){
      return fallback;
    }
  }

  function writeJson(key, val){
    try{ localStorage.setItem(key, JSON.stringify(val)); }catch(e){}
  }

  function getLockState(username){
    var locks = readJson(LOCK_KEY, {});
    var rec = locks[username] || { fails: 0, until: 0 };
    if(rec.until && Date.now() > rec.until){
      rec = { fails: 0, until: 0 };
      locks[username] = rec;
      writeJson(LOCK_KEY, locks);
    }
    return rec;
  }

  function recordFailedAttempt(username){
    var locks = readJson(LOCK_KEY, {});
    var rec = getLockState(username);
    rec.fails = (rec.fails || 0) + 1;
    if(rec.fails >= 5){
      rec.until = Date.now() + 30000; // 30 sec cooldown after 5 wrong tries
    }
    locks[username] = rec;
    writeJson(LOCK_KEY, locks);
    return rec;
  }

  function clearFailedAttempt(username){
    var locks = readJson(LOCK_KEY, {});
    if(locks[username]){
      delete locks[username];
      writeJson(LOCK_KEY, locks);
    }
  }

  function sanitizeUsername(raw){
    return String(raw || "").trim().toLowerCase().replace(/[^a-z0-9_.-]/g, "");
  }

  function sanitizeName(raw){
    return String(raw || "").trim().replace(/[<>]/g, "").slice(0, 60);
  }

  function hideOldWelcomeScreen(){
    var nodes = document.querySelectorAll("div, section, modal, dialog, aside");
    nodes.forEach(function(el){
      if(!el || el.id === "spAuthModal" || (el.closest && el.closest("#spAuthModal"))) return;
      var txt = (el.innerText || "").toLowerCase();
      if(!txt || txt.length > 600) return;
      if(txt.indexOf("welcome to spark") !== -1){
        el.style.setProperty("display", "none", "important");
        el.style.setProperty("visibility", "hidden", "important");
      }
    });
  }

  function syncAppSessionKeys(sessionObj){
    try{
      if(sessionObj && sessionObj.username){
        localStorage.setItem("spark_student_name", sessionObj.name);
        localStorage.setItem("studentName", sessionObj.name);
        localStorage.setItem("spark_student_username", sessionObj.username);
        localStorage.setItem("spark_user_name", sessionObj.name);
      } else {
        localStorage.removeItem(SESSION_KEY);
        localStorage.removeItem("spark_student_name");
        localStorage.removeItem("studentName");
        localStorage.removeItem("spark_student_username");
        localStorage.removeItem("spark_user_name");
      }
    }catch(e){}
  }

  window.sparkGetCurrentUser = function(){
    var users = readJson(USERS_KEY, {});
    var sess = readJson(SESSION_KEY, null);
    if(!sess || !sess.username || !sess.token) return null;
    var u = users[sess.username];
    if(!u || u.sessionToken !== sess.token) return null;
    return { username: u.username, name: u.name, token: sess.token };
  };

  window.sparkSwitchAuthTab = function(nextMode){
    authMode = (nextMode === "login") ? "login" : "signup";
    var isSignup = (authMode === "signup");
    var tabSignup = document.getElementById("spTabSignup");
    var tabLogin = document.getElementById("spTabLogin");
    var nameWrap = document.getElementById("spSignupNameWrap");
    var submitBtn = document.getElementById("spAuthSubmitBtn");
    var msgEl = document.getElementById("spAuthMsg");

    if(tabSignup) tabSignup.classList.toggle("active", isSignup);
    if(tabLogin) tabLogin.classList.toggle("active", !isSignup);
    if(nameWrap) nameWrap.style.display = isSignup ? "block" : "none";
    if(submitBtn) submitBtn.textContent = isSignup ? "Create Account" : "Login";
    if(msgEl) msgEl.textContent = "";
  };

  function openAuthGate(preferredMode){
    hideOldWelcomeScreen();
    var users = readJson(USERS_KEY, {});
    var hasUsers = Object.keys(users).length > 0;
    window.sparkSwitchAuthTab(preferredMode || (hasUsers ? "login" : "signup"));
    var passEl = document.getElementById("spAuthPass");
    if(passEl) passEl.value = "";
    var modal = document.getElementById("spAuthModal");
    if(modal){
      modal.classList.add("open");
      modal.style.setProperty("display", "flex", "important");
      modal.style.setProperty("z-index", "2147483647", "important");
    }
  }

  function closeAuthGate(){
    var modal = document.getElementById("spAuthModal");
    if(modal){
      modal.classList.remove("open");
      modal.style.setProperty("display", "none", "important");
    }
  }

  function renderUserPill(userObj){
    var pill = document.getElementById("spUserPill");
    if(!pill){
      pill = document.createElement("button");
      pill.id = "spUserPill";
      pill.type = "button";
      document.body.appendChild(pill);
    }
    pill.textContent = userObj.name + " | Logout";
    pill.onclick = window.sparkLogoutUser;
    pill.ontouchend = window.sparkLogoutUser;
  }

  window.sparkLogoutUser = function(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
      try{ ev.stopImmediatePropagation(); }catch(e){}
    }
    var users = readJson(USERS_KEY, {});
    var sess = readJson(SESSION_KEY, null);
    if(sess && sess.username && users[sess.username]){
      delete users[sess.username].sessionToken;
      writeJson(USERS_KEY, users);
    }
    syncAppSessionKeys(null);
    var pill = document.getElementById("spUserPill");
    if(pill && pill.parentNode) pill.parentNode.removeChild(pill);
    openAuthGate("login");
  };

  window.sparkSubmitAuth = async function(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
    }
    if(isSubmitting) return;

    var nameEl = document.getElementById("spAuthName");
    var userEl = document.getElementById("spAuthUser");
    var passEl = document.getElementById("spAuthPass");
    var msgEl = document.getElementById("spAuthMsg");

    var username = sanitizeUsername(userEl ? userEl.value : "");
    var password = String((passEl && passEl.value) || "");
    var rawName = sanitizeName(nameEl ? nameEl.value : "");

    if(!username || username.length < 3){
      if(msgEl) msgEl.textContent = "Username minimum 3 chars (letters/numbers/_) irbeku.";
      return;
    }
    if(!password || password.length < 4){
      if(msgEl) msgEl.textContent = "Password/PIN minimum 4 characters irbeku.";
      return;
    }

    var lock = getLockState(username);
    if(lock.until && Date.now() < lock.until){
      var secLeft = Math.ceil((lock.until - Date.now()) / 1000);
      if(msgEl) msgEl.textContent = "Too many attempts. Wait " + secLeft + "s.";
      return;
    }

    isSubmitting = true;
    var users = readJson(USERS_KEY, {});

    try{
      if(authMode === "signup"){
        if(users[username]){
          if(msgEl) msgEl.textContent = "Username already taken. Switch to Login.";
          return;
        }
        var finalName = rawName || username;
        var salt = genSaltHex();
        var hash = await derivePasswordHash(password, salt, username);
        var token = genTokenHex();

        users[username] = {
          username: username,
          name: finalName,
          salt: salt,
          hash: hash,
          sessionToken: token,
          createdAt: Date.now()
        };
        writeJson(USERS_KEY, users);
        clearFailedAttempt(username);

        var sessObj = { username: username, name: finalName, token: token, loginAt: Date.now() };
        writeJson(SESSION_KEY, sessObj);
        syncAppSessionKeys(sessObj);
        closeAuthGate();
        renderUserPill(sessObj);
      } else {
        var acc = users[username];
        if(!acc){
          var st1 = recordFailedAttempt(username);
          if(msgEl) msgEl.textContent = "Account not found. (" + st1.fails + "/5)";
          return;
        }
        var candidateHash = await derivePasswordHash(password, acc.salt, username);
        if(candidateHash !== acc.hash){
          var st2 = recordFailedAttempt(username);
          if(msgEl) msgEl.textContent = "Invalid password/PIN. (" + st2.fails + "/5)";
          return;
        }
        var newToken = genTokenHex();
        acc.sessionToken = newToken;
        users[username] = acc;
        writeJson(USERS_KEY, users);
        clearFailedAttempt(username);

        var validSess = { username: acc.username, name: acc.name, token: newToken, loginAt: Date.now() };
        writeJson(SESSION_KEY, validSess);
        syncAppSessionKeys(validSess);
        closeAuthGate();
        renderUserPill(validSess);
      }
    } finally {
      isSubmitting = false;
    }
  };

  function bindAuthControls(){
    var tabSignup = document.getElementById("spTabSignup");
    var tabLogin = document.getElementById("spTabLogin");
    var submitBtn = document.getElementById("spAuthSubmitBtn");

    if(tabSignup && !tabSignup.dataset.spBound){
      tabSignup.dataset.spBound = "1";
      tabSignup.addEventListener("click", function(e){ e.preventDefault(); e.stopPropagation(); window.sparkSwitchAuthTab("signup"); }, true);
    }
    if(tabLogin && !tabLogin.dataset.spBound){
      tabLogin.dataset.spBound = "1";
      tabLogin.addEventListener("click", function(e){ e.preventDefault(); e.stopPropagation(); window.sparkSwitchAuthTab("login"); }, true);
    }
    if(submitBtn && !submitBtn.dataset.spBound){
      submitBtn.dataset.spBound = "1";
      submitBtn.addEventListener("click", window.sparkSubmitAuth, true);
    }
  }

  document.addEventListener("click", function(e){
    var t = e.target;
    if(!t) return;
    if(t.closest && t.closest("#spAuthModal")) return;
    var btn = (t.closest && t.closest("button, a, [role='button'], div, span, li")) || t;
    var txt = ((btn.innerText || btn.textContent || "") + " " + (btn.id || "")).trim().toLowerCase();
    if(btn.id === "spUserPill" || /\b(logout|log\s*out|sign\s*out)\b/.test(txt)){
      window.sparkLogoutUser(e);
    }
  }, true);

  bindAuthControls();
  var active = window.sparkGetCurrentUser();
  if(active){
    syncAppSessionKeys(active);
    closeAuthGate();
    renderUserPill(active);
  } else {
    syncAppSessionKeys(null);
    openAuthGate();
  }

  setInterval(function(){
    hideOldWelcomeScreen();
    bindAuthControls();
  }, 600);
})();
</script>
<!-- SPARK_AUTH_FLOW_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", strong_auth_block + "\n</body>", 1)
else:
    html = html + strong_auth_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Build clean salted SHA-256 Sign Up, Login, and reliable Logout" && git push')
print("🛡️ STRONG CLEAN SIGN UP / LOGIN PUSHED! v=", ver)
