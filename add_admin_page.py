import base64, json, os, re

ADMIN_PIN = "0707"

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Add Admin button to dock + Admin badge CSS
if ".sp-fab-adm" not in html:
    html = html.replace(
        ".sp-fab-att{background:#16a34a}",
        ".sp-fab-att{background:#16a34a}.sp-fab-adm{background:#111827}.sp-hdr-dark{background:#111827}.b-adm{background:#fef3c7;color:#b45309}"
    )

if 'id="admFabBtn"' not in html:
    html = html.replace(
        '<button id="attFabBtn"',
        '<button id="admFabBtn" class="sp-fab sp-fab-adm" style="display:none;" onclick="openAdminModal()">👑 Admin</button>\n  <button id="attFabBtn"'
    )

# 2. Make Profile avatar 5-tap secret trigger
html = html.replace(
    '<div style="font-size:38px;margin-bottom:4px;">👤</div>',
    '<div id="profAvatar" onclick="tapSecretAdmin()" style="font-size:38px;margin-bottom:4px;cursor:pointer;user-select:none;">👤</div>'
)

# 3. Add hidden inline Admin PIN box inside Profile Modal
if 'id="admPinBox"' not in html:
    pin_box = '''
      <div id="admPinBox" class="sp-card" style="display:none;background:#fffbeb;border-color:#fde68a;">
        <div style="font-weight:800;font-size:13px;margin-bottom:6px;color:#92400e;">👑 Admin Unlock</div>
        <div class="sp-row" style="margin-bottom:0;">
          <input id="admPinInp" type="password" inputmode="numeric" class="sp-inp" placeholder="Enter Admin PIN">
          <button class="sp-btn" style="background:#111827;color:#fff;" onclick="unlockAdminRole()">Unlock</button>
        </div>
        <div id="admPinErr" style="color:#dc2626;font-size:12px;font-weight:700;margin-top:6px;"></div>
      </div>

      <button id="spLogoutBtn"'''
    html = html.replace('<button id="spLogoutBtn"', pin_box, 1)

# 4. Add Admin Page Modal right before <script>
if 'id="admModal"' not in html:
    adm_modal = '''
<!-- ADMIN PAGE MODAL -->
<div id="admModal" class="sp-modal">
  <div class="sp-box">
    <div class="sp-hdr sp-hdr-dark">
      <span>👑 SPARK EM Admin Panel</span>
      <button class="sp-close" onclick="closeAdminModal()">×</button>
    </div>
    <div class="sp-body">
      <div class="sp-card" style="background:#fffbeb;border-color:#fde68a;">
        <div style="font-weight:800;font-size:14px;color:#92400e;margin-bottom:4px;">⚡ Admin Controls</div>
        <div style="font-size:12px;color:#78350f;">Teacher Login Gate: <strong id="admGateStat">Checking...</strong></div>
        <div style="font-size:11px;color:#92400e;margin-top:4px;">Telegram bot alli <b>/open</b> athava <b>/close</b> kalsi control madu.</div>
      </div>

      <div class="sp-card">
        <div style="font-weight:700;font-size:13px;margin-bottom:8px;">Quick Actions</div>
        <div class="sp-row">
          <button class="sp-btn sp-green" style="flex:1;" onclick="closeAdminModal();openAttModal();">📋 Open Attendance</button>
          <button class="sp-btn sp-blue" style="flex:1;" onclick="checkAdminGateStat()">🔄 Refresh Gate</button>
        </div>
      </div>

      <div class="sp-card">
        <div style="font-weight:700;font-size:13px;margin-bottom:6px;">📢 Send Note to Telegram Bot</div>
        <div class="sp-row" style="margin-bottom:0;">
          <input id="admTgMsg" type="text" class="sp-inp" placeholder="Type message to bot...">
          <button class="sp-btn" style="background:#111827;color:#fff;" onclick="sendAdminNote()">Send</button>
        </div>
        <div id="admTgOut" style="font-size:12px;font-weight:700;color:#15803d;margin-top:6px;"></div>
      </div>
    </div>
  </div>
</div>
'''
    html = html.replace('<script>\n(function(){', adm_modal + '\n<script>\n(function(){', 1)

# 5. Update refreshUI() to support admin role
old_refresh_if = 'if(role === "mam"){'
new_refresh_if = '''if(role === "admin"){
      badge.className = "sp-badge b-adm";
      badge.textContent = "👑 Admin";
      document.getElementById("mamVerifyBox").style.display = "none";
      document.getElementById("attFabBtn").style.display = "flex";
      document.getElementById("admFabBtn").style.display = "flex";
    }else if(role === "mam"){'''

if 'if(role === "admin"){' not in html:
    html = html.replace(old_refresh_if, new_refresh_if, 1)
    html = html.replace(
        'document.getElementById("attFabBtn").style.display = "flex";\n    }else if(role === "pending_mam"){',
        'document.getElementById("attFabBtn").style.display = "flex";\n      document.getElementById("admFabBtn").style.display = "none";\n    }else if(role === "pending_mam"){'
    )
    html = html.replace(
        'document.getElementById("attFabBtn").style.display = "none";\n    }else{',
        'document.getElementById("attFabBtn").style.display = "none";\n      document.getElementById("admFabBtn").style.display = "none";\n    }else{'
    )
    html = html.replace(
        'document.getElementById("attFabBtn").style.display = "none";\n    }\n  }',
        'document.getElementById("attFabBtn").style.display = "none";\n      document.getElementById("admFabBtn").style.display = "none";\n    }\n  }'
    )

# 6. Allow Admin to open Attendance & use decent chime
html = html.replace('if(getRole() !== "mam") return;', 'if(getRole() !== "mam" && getRole() !== "admin") return;')
html = html.replace('if(role === "mam" || role === "pending_mam"){', 'if(role === "mam" || role === "pending_mam" || role === "admin"){')

# 7. Hide admFabBtn on logout
html = html.replace(
    'document.getElementById("attFabBtn").style.display = "none";',
    'document.getElementById("attFabBtn").style.display = "none";\n    var ab = document.getElementById("admFabBtn"); if(ab) ab.style.display = "none";',
    1
)

# 8. Add Admin JS functions
if "window.tapSecretAdmin" not in html:
    adm_js = f'''
  var ADMIN_PIN = "{ADMIN_PIN}";
  var admTapCount = 0, admTapTimer = null;

  window.tapSecretAdmin = function(){{
    if(getRole() === "admin") return;
    admTapCount++;
    clearTimeout(admTapTimer);
    admTapTimer = setTimeout(function(){{ admTapCount = 0; }}, 2000);
    if(admTapCount >= 5){{
      admTapCount = 0;
      document.getElementById("admPinBox").style.display = "block";
      document.getElementById("admPinInp").value = "";
      document.getElementById("admPinErr").textContent = "";
    }}
  }};

  window.unlockAdminRole = function(){{
    var pin = document.getElementById("admPinInp").value.trim();
    if(pin === ADMIN_PIN){{
      localStorage.setItem(K_ROLE, "admin");
      document.getElementById("admPinBox").style.display = "none";
      refreshUI();
      playDecentChime();
      sendTg("👑 Admin Logged In\\n👤 Name: " + getName() + "\\n🆔 ID: " + getUid());
    }}else{{
      document.getElementById("admPinErr").textContent = "Wrong PIN!";
    }}
  }};

  window.openAdminModal = function(){{
    if(getRole() !== "admin") return;
    document.getElementById("admModal").style.display = "flex";
    checkAdminGateStat();
  }};
  window.closeAdminModal = function(){{ document.getElementById("admModal").style.display = "none"; }};

  window.checkAdminGateStat = function(){{
    var el = document.getElementById("admGateStat");
    if(!el) return;
    el.textContent = "Checking...";
    fetch("https://api.telegram.org/bot" + TG_TOKEN + "/getUpdates?offset=-20&_=" + Date.now())
      .then(function(r){{ return r.json(); }})
      .then(function(data){{
        var updates = (data && data.result) ? data.result : [];
        var isOpen = false;
        for(var i = updates.length - 1; i >= 0; i--){{
          var m = updates[i].message || updates[i].edited_message;
          if(m && m.text && String(m.chat.id) === String(TG_CHAT_ID)){{
            var t = m.text.trim().toLowerCase();
            if(t.indexOf("/open") === 0){{ isOpen = true; break; }}
            if(t.indexOf("/close") === 0){{ isOpen = false; break; }}
          }}
        }}
        el.textContent = isOpen ? "🟢 OPEN (Visible)" : "🔴 CLOSED (Hidden)";
      }})
      .catch(function(){{ el.textContent = "Offline"; }});
  }};

  window.sendAdminNote = function(){{
    var inp = document.getElementById("admTgMsg");
    var txt = inp.value.trim();
    if(!txt) return;
    sendTg("📢 Admin Note:\\n" + txt);
    inp.value = "";
    document.getElementById("admTgOut").textContent = "✅ Sent to Telegram!";
    setTimeout(function(){{ document.getElementById("admTgOut").textContent = ""; }}, 2500);
  }};
'''
    html = html.replace("window.openProfileModal =", adm_js + "\n  window.openProfileModal =", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add hidden Admin role & Admin Panel page" && git push')
print("👑 HIDDEN ADMIN PAGE PUSHED!")
