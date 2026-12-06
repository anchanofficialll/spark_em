import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_AUTH_FLOW_START -->.*?<!-- SPARK_AUTH_FLOW_END -->', '', html, flags=re.S)

full_vault_block = r"""
<!-- SPARK_AUTH_FLOW_START -->
<style id="sparkFullVaultCss">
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
      <p>Student Account, Coins & Points Vault</p>
    </div>

    <div class="sp-auth-tabs">
      <button type="button" id="spTabSignup" class="sp-auth-tab active">Sign Up</button>
      <button type="button" id="spTabLogin" class="sp-auth-tab">Login</button>
    </div>

    <div id="spSignupNameWrap" class="sp-auth-field">
      <label for="spAuthName">Student Name</label>
      <input id="spAuthName" type="text" placeholder="Enter your name" autocomplete="name" />
    </div>

    <div class="sp-auth-field">
      <label for="spAuthUser">Username</label>
      <input id="spAuthUser" type="text" placeholder="e.g. sanketh_07" autocomplete="username" />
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
  var VAULT_KEY = "spark_em_accounts_vault_v3";
  var SESSION_KEY = "spark_em_session_v3";
  var LOCK_KEY = "spark_em_locks_v3";

  var ECON_KEYS = [
    "spark_coins", "coins", "spark_em_coins", "userCoins", "sp_coins",
    "points", "spark_points", "xp", "spark_xp", "score", "spark_score",
    "streak", "spark_streak", "answered_ids", "spark_answered", "quiz_history", "spark_history"
  ];

  var authMode = "signup";

  function readJson(key, fallback){
    try{
      var raw = localStorage.getItem(key);
      if(!raw) return fallback;
      var val = JSON.parse(raw);
      return (val !== null && val !== undefined) ? val : fallback;
    }catch(e){
      return fallback;
    }
  }

  function writeJson(key, val){
    try{ localStorage.setItem(key, JSON.stringify(val)); }catch(e){}
  }

  function makeSalt(){
    var s = "";
    var chars = "abcdef0123456789";
    for(var i = 0; i < 24; i++){
      s += chars[Math.floor(Math.random() * chars.length)];
    }
    return s;
  }

  function makeToken(){
    return makeSalt() + makeSalt();
  }

  function hashCredential(password, salt, username){
    var input = String(username) + "|" + String(salt) + "|" + String(password);
    var h1 = 0x811c9dc5;
    var h2 = 0x01000193;
    var h3 = 0x9e3779b9;
    for(var round = 0; round < 64; round++){
      var str = input + "#" + round;
      for(var i = 0; i < str.length; i++){
        var c = str.charCodeAt(i) + round;
        h1 ^= c;
        h1 = Math.imul(h1, 16777619);
        h2 = Math.imul(h2 ^ c, 2246822519) + (h1 >>> 13);
        h3 ^= (h2 >>> 7) + c;
        h3 = Math.imul(h3, 3266489917);
      }
    }
    return "v3$" + (h1 >>> 0).toString(16).padStart(8, "0")
               + (h2 >>> 0).toString(16).padStart(8, "0")
               + (h3 >>> 0).toString(16).padStart(8, "0");
  }

  function cleanUser(raw){
    return String(raw || "").trim().toLowerCase().replace(/[^a-z0-9_.-]/g, "");
  }

  function cleanName(raw){
    return String(raw || "").trim().replace(/[<>]/g, "").slice(0, 60);
  }

  function getLock(u){
    var locks = readJson(LOCK_KEY, {});
    var rec = locks[u] || { fails: 0, until: 0 };
    if(rec.until && Date.now() > rec.until){
      rec = { fails: 0, until: 0 };
      locks[u] = rec;
      writeJson(LOCK_KEY, locks);
    }
    return rec;
  }

  function addFail(u){
    var locks = readJson(LOCK_KEY, {});
    var rec = getLock(u);
    rec.fails = (rec.fails || 0) + 1;
    if(rec.fails >= 5){
      rec.until = Date.now() + 30000;
    }
    locks[u] = rec;
    writeJson(LOCK_KEY, locks);
    return rec;
  }

  function clearFail(u){
    var locks = readJson(LOCK_KEY, {});
    if(locks[u]){
      delete locks[u];
      writeJson(LOCK_KEY, locks);
    }
  }

  function captureUserProgressSnapshot(){
    var snap = {};
    for(var i = 0; i < ECON_KEYS.length; i++){
      var k = ECON_KEYS[i];
      try{
        var v = localStorage.getItem(k);
        if(v !== null){
          snap[k] = v;
        }
      }catch(e){}
    }
    var coinVal = 0;
    ["spark_coins", "coins", "spark_em_coins", "userCoins", "sp_coins"].forEach(function(ck){
      if(snap[ck] !== undefined && !isNaN(Number(snap[ck]))){
        coinVal = Math.max(coinVal, Number(snap[ck]));
      }
    });
    var pointVal = 0;
    ["points", "spark_points", "xp", "spark_xp", "score", "spark_score"].forEach(function(pk){
      if(snap[pk] !== undefined && !isNaN(Number(snap[pk]))){
        pointVal = Math.max(pointVal, Number(snap[pk]));
      }
    });
    return {
      coins: coinVal,
      points: pointVal,
      data: snap
    };
  }

  function applyUserProgressSnapshot(acc){
    // First clear existing economy keys so previous user's values never leak
    for(var i = 0; i < ECON_KEYS.length; i++){
      try{ localStorage.removeItem(ECON_KEYS[i]); }catch(e){}
    }
    var savedData = (acc && acc.data && typeof acc.data === "object") ? acc.data : {};
    Object.keys(savedData).forEach(function(k){
      if(ECON_KEYS.indexOf(k) !== -1){
        try{ localStorage.setItem(k, String(savedData[k])); }catch(e){}
      }
    });

    var coinsNum = Math.max(0, Number(acc && acc.coins) || 0);
    var pointsNum = Math.max(0, Number(acc && acc.points) || 0);

    ["spark_coins", "coins", "spark_em_coins", "userCoins", "sp_coins"].forEach(function(ck){
      try{ localStorage.setItem(ck, String(coinsNum)); }catch(e){}
    });
    ["points", "spark_points", "xp", "spark_xp", "score", "spark_score"].forEach(function(pk){
      try{ localStorage.setItem(pk, String(pointsNum)); }catch(e){}
    });

    if(typeof window.sparkSetCoins === "function"){
      try{ window.sparkSetCoins(coinsNum); }catch(e){}
    }
    if(typeof window.sparkSetPoints === "function"){
      try{ window.sparkSetPoints(pointsNum); }catch(e){}
    }
  }

  function saveCurrentUserVault(){
    var sess = readJson(SESSION_KEY, null);
    if(!sess || !sess.username) return;
    var vault = readJson(VAULT_KEY, {});
    var acc = vault[sess.username];
    if(!acc) return;
    var snapObj = captureUserProgressSnapshot();
    acc.coins = snapObj.coins;
    acc.points = snapObj.points;
    acc.data = snapObj.data;
    acc.updatedAt = Date.now();
    vault[sess.username] = acc;
    writeJson(VAULT_KEY, vault);
  }

  function hideOldWelcome(){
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

  function renderPill(acc){
    var pill = document.getElementById("spUserPill");
    if(!pill){
      pill = document.createElement("button");
      pill.id = "spUserPill";
      pill.type = "button";
      document.body.appendChild(pill);
    }
    var c = Number(acc.coins) || 0;
    var p = Number(acc.points) || 0;
    pill.textContent = acc.name + " • " + c + "C / " + p + "P | Logout";
    pill.onclick = window.sparkLogoutUser;
    pill.ontouchend = window.sparkLogoutUser;
  }

  function openModal(modeHint){
    hideOldWelcome();
    var vault = readJson(VAULT_KEY, {});
    var hasAccounts = Object.keys(vault).length > 0;
    window.sparkSwitchAuthTab(modeHint || (hasAccounts ? "login" : "signup"));
    var passEl = document.getElementById("spAuthPass");
    if(passEl) passEl.value = "";
    var modal = document.getElementById("spAuthModal");
    if(modal){
      modal.classList.add("open");
      modal.style.setProperty("display", "flex", "important");
      modal.style.setProperty("z-index", "2147483647", "important");
    }
  }

  function closeModal(){
    var modal = document.getElementById("spAuthModal");
    if(modal){
      modal.classList.remove("open");
      modal.style.setProperty("display", "none", "important");
    }
  }

  window.sparkSwitchAuthTab = function(nextMode){
    authMode = (nextMode === "login") ? "login" : "signup";
    var isSignup = (authMode === "signup");
    var tSign = document.getElementById("spTabSignup");
    var tLog = document.getElementById("spTabLogin");
    var nameBox = document.getElementById("spSignupNameWrap");
    var btn = document.getElementById("spAuthSubmitBtn");
    var msg = document.getElementById("spAuthMsg");
    if(tSign) tSign.classList.toggle("active", isSignup);
    if(tLog) tLog.classList.toggle("active", !isSignup);
    if(nameBox) nameBox.style.display = isSignup ? "block" : "none";
    if(btn) btn.textContent = isSignup ? "Create Account" : "Login";
    if(msg) msg.textContent = "";
  };

  window.sparkLogoutUser = function(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
      try{ ev.stopImmediatePropagation(); }catch(e){}
    }
    saveCurrentUserVault();
    var vault = readJson(VAULT_KEY, {});
    var sess = readJson(SESSION_KEY, null);
    if(sess && sess.username && vault[sess.username]){
      delete vault[sess.username].token;
      writeJson(VAULT_KEY, vault);
    }
    try{
      localStorage.removeItem(SESSION_KEY);
      localStorage.removeItem("spark_student_name");
      localStorage.removeItem("studentName");
      localStorage.removeItem("spark_student_username");
    }catch(e){}
    applyUserProgressSnapshot({ coins: 0, points: 0, data: {} });
    var pill = document.getElementById("spUserPill");
    if(pill && pill.parentNode) pill.parentNode.removeChild(pill);
    openModal("login");
  };

  window.sparkSubmitAuth = function(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
    }
    var nameEl = document.getElementById("spAuthName");
    var userEl = document.getElementById("spAuthUser");
    var passEl = document.getElementById("spAuthPass");
    var msgEl = document.getElementById("spAuthMsg");

    var username = cleanUser(userEl ? userEl.value : "");
    var password = String((passEl && passEl.value) || "");
    var fullName = cleanName(nameEl ? nameEl.value : "");

    if(username.length < 3){
      if(msgEl) msgEl.textContent = "Username minimum 3 characters irbeku.";
      return;
    }
    if(password.length < 4){
      if(msgEl) msgEl.textContent = "Password/PIN minimum 4 characters irbeku.";
      return;
    }

    var lock = getLock(username);
    if(lock.until && Date.now() < lock.until){
      var secs = Math.ceil((lock.until - Date.now()) / 1000);
      if(msgEl) msgEl.textContent = "Too many attempts. Wait " + secs + "s.";
      return;
    }

    var vault = readJson(VAULT_KEY, {});

    if(authMode === "signup"){
      if(vault[username]){
        if(msgEl) msgEl.textContent = "Ee username already ide. Login tab click madi.";
        return;
      }
      var salt = makeSalt();
      var hash = hashCredential(password, salt, username);
      var token = makeToken();
      var finalName = fullName || username;

      var newAcc = {
        username: username,
        name: finalName,
        salt: salt,
        hash: hash,
        token: token,
        coins: 0,
        points: 0,
        data: {},
        createdAt: Date.now(),
        updatedAt: Date.now()
      };
      vault[username] = newAcc;
      writeJson(VAULT_KEY, vault);
      clearFail(username);

      writeJson(SESSION_KEY, { username: username, name: finalName, token: token });
      try{
        localStorage.setItem("spark_student_name", finalName);
        localStorage.setItem("studentName", finalName);
        localStorage.setItem("spark_student_username", username);
      }catch(e){}
      applyUserProgressSnapshot(newAcc);
      closeModal();
      renderPill(newAcc);
    } else {
      var acc = vault[username];
      if(!acc){
        var f1 = addFail(username);
        if(msgEl) msgEl.textContent = "Account found aagilla. (" + f1.fails + "/5)";
        return;
      }
      var checkHash = hashCredential(password, acc.salt, username);
      if(checkHash !== acc.hash){
        var f2 = addFail(username);
        if(msgEl) msgEl.textContent = "Wrong password/PIN. (" + f2.fails + "/5)";
        return;
      }
      var newTok = makeToken();
      acc.token = newTok;
      acc.coins = Math.max(0, Number(acc.coins) || 0);
      acc.points = Math.max(0, Number(acc.points) || 0);
      acc.data = (acc.data && typeof acc.data === "object") ? acc.data : {};
      vault[username] = acc;
      writeJson(VAULT_KEY, vault);
      clearFail(username);

      writeJson(SESSION_KEY, { username: acc.username, name: acc.name, token: newTok });
      try{
        localStorage.setItem("spark_student_name", acc.name);
        localStorage.setItem("studentName", acc.name);
        localStorage.setItem("spark_student_username", acc.username);
      }catch(e){}
      applyUserProgressSnapshot(acc);
      closeModal();
      renderPill(acc);
    }
  };

  window.sparkGetCurrentUser = function(){
    var vault = readJson(VAULT_KEY, {});
    var sess = readJson(SESSION_KEY, null);
    if(!sess || !sess.username || !sess.token) return null;
    var acc = vault[sess.username];
    if(!acc || acc.token !== sess.token) return null;
    return acc;
  };

  function bindButtons(){
    var sBtn = document.getElementById("spTabSignup");
    var lBtn = document.getElementById("spTabLogin");
    var subBtn = document.getElementById("spAuthSubmitBtn");
    if(sBtn && !sBtn.dataset.spB){
      sBtn.dataset.spB = "1";
      sBtn.addEventListener("click", function(e){ e.preventDefault(); e.stopPropagation(); window.sparkSwitchAuthTab("signup"); }, true);
    }
    if(lBtn && !lBtn.dataset.spB){
      lBtn.dataset.spB = "1";
      lBtn.addEventListener("click", function(e){ e.preventDefault(); e.stopPropagation(); window.sparkSwitchAuthTab("login"); }, true);
    }
    if(subBtn && !subBtn.dataset.spB){
      subBtn.dataset.spB = "1";
      subBtn.addEventListener("click", window.sparkSubmitAuth, true);
    }
  }

  document.addEventListener("click", function(e){
    var t = e.target;
    if(!t) return;
    if(t.closest && t.closest("#spAuthModal")) return;
    var el = (t.closest && t.closest("button, a, [role='button'], div, span, li")) || t;
    var txt = ((el.innerText || el.textContent || "") + " " + (el.id || "")).trim().toLowerCase();
    if(el.id === "spUserPill" || /\b(logout|log\s*out|sign\s*out)\b/.test(txt)){
      window.sparkLogoutUser(e);
    }
  }, true);

  bindButtons();
  var activeAcc = window.sparkGetCurrentUser();
  if(activeAcc){
    applyUserProgressSnapshot(activeAcc);
    closeModal();
    renderPill(activeAcc);
  } else {
    openModal();
  }

  setInterval(function(){
    hideOldWelcome();
    bindButtons();
    var cur = window.sparkGetCurrentUser();
    if(cur){
      saveCurrentUserVault();
      var refreshed = readJson(VAULT_KEY, {})[cur.username];
      if(refreshed) renderPill(refreshed);
    }
  }, 1000);
})();
</script>
<!-- SPARK_AUTH_FLOW_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", full_vault_block + "\n</body>", 1)
else:
    html = html + full_vault_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Persist full user points, coins, and progress per account" && git push')
print("⭐ FULL USER POINTS & COINS VAULT PUSHED! v=", ver)
