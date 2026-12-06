import base64, json, os, re

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Make Welcome header 3-tap trigger
html = html.replace(
    '<span>⚡ Welcome to SPARK EM</span>',
    '<span onclick="tapLoginAdmin()" style="cursor:pointer;user-select:none;">⚡ Welcome to SPARK EM</span>',
    1
)

# 2. Add hidden Admin role card inside .ob-roles + Admin PIN input below it
if 'id="obRoleAdm"' not in html:
    old_mam_card = '''        <div id="obRoleMam" class="ob-role" style="display:none;" onclick="pickObRole('teacher')">
          <div class="ob-role-ico">👩‍🏫</div>
          <div class="ob-role-txt">Teacher</div>
        </div>
      </div>'''
    new_cards = '''        <div id="obRoleMam" class="ob-role" style="display:none;" onclick="pickObRole('teacher')">
          <div class="ob-role-ico">👩‍🏫</div>
          <div class="ob-role-txt">Teacher</div>
        </div>
        <div id="obRoleAdm" class="ob-role" style="display:none;border-color:#f59e0b;background:#fffbeb;" onclick="pickObRole('admin')">
          <div class="ob-role-ico">👑</div>
          <div class="ob-role-txt">Admin</div>
        </div>
      </div>
      <input id="obAdmPin" type="password" inputmode="numeric" class="sp-inp" placeholder="Enter Admin PIN" style="display:none;margin-bottom:12px;">'''
    html = html.replace(old_mam_card, new_cards, 1)

# 3. Update pickObRole() to support 'admin' + add tapLoginAdmin()
old_pick = re.search(r'window\.pickObRole = function\(r\)\{.*?\n  \};', html, flags=re.S)
new_pick = r'''var loginAdmTaps = 0, loginAdmTimer = null;
  window.tapLoginAdmin = function(){
    loginAdmTaps++;
    clearTimeout(loginAdmTimer);
    loginAdmTimer = setTimeout(function(){ loginAdmTaps = 0; }, 2000);
    if(loginAdmTaps >= 3){
      loginAdmTaps = 0;
      var admCard = document.getElementById("obRoleAdm");
      if(admCard) admCard.style.display = "block";
      pickObRole("admin");
    }
  };

  window.pickObRole = function(r){
    selectedObRole = r;
    document.getElementById("obRoleStu").classList.toggle("active", r === "student");
    document.getElementById("obRoleMam").classList.toggle("active", r === "teacher");
    var admCard = document.getElementById("obRoleAdm");
    if(admCard) admCard.classList.toggle("active", r === "admin");
    var pinInp = document.getElementById("obAdmPin");
    if(pinInp) pinInp.style.display = (r === "admin") ? "block" : "none";
    if(r === "teacher" || r === "admin") playDecentChime();
  };'''

if old_pick:
    html = html.replace(old_pick.group(0), new_pick, 1)

# 4. Update finishOnboarding() to handle admin login with PIN
old_fin = re.search(r'if\(selectedObRole === "teacher"\)\{.*?\}else\{\s*localStorage\.setItem\(K_ROLE, "student"\);.*?\}', html, flags=re.S)
new_fin = r'''if(selectedObRole === "admin"){
      var pinVal = (document.getElementById("obAdmPin").value || "").trim();
      if(pinVal !== ADMIN_PIN){
        document.getElementById("obErr").textContent = "Wrong Admin PIN!";
        return;
      }
      localStorage.setItem(K_ROLE, "admin");
      playDecentChime();
      sendTg("👑 Admin Logged In\n👤 Name: " + name + "\n🆔 ID: " + uid);
    }else if(selectedObRole === "teacher"){
      localStorage.setItem(K_ROLE, "pending_mam");
      playDecentChime();
      sendTgVerifyBtn(name, uid);
    }else{
      localStorage.setItem(K_ROLE, "student");
      sendTg("⚡ New Student Joined\n👤 Name: " + name + "\n🆔 ID: " + uid);
    }'''

if old_fin:
    html = html.replace(old_fin.group(0), new_fin, 1)

# 5. Reset hidden Admin card on Logout
html = html.replace(
    'pickObRole("student");',
    'var ac = document.getElementById("obRoleAdm"); if(ac) ac.style.display = "none";\n    var ap = document.getElementById("obAdmPin"); if(ap){ ap.value = ""; ap.style.display = "none"; }\n    pickObRole("student");',
    1
)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add hidden Admin option directly on login screen" && git push')
print("🚀 LOGIN SCREEN ADMIN OPTION PUSHED!")
