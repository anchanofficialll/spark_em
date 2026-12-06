import base64, json, os, re, urllib.request, urllib.parse

# Auto-read Telegram Token & Chat ID
TG_BOT_TOKEN, TG_CHAT_ID = "", ""
for fn in ["update_spark_tg.py", "make_tg_verify.py", "add_onboard_sound.py"]:
    if os.path.exists(fn):
        txt = open(fn, "r", encoding="utf-8").read()
        tm = re.search(r'TG_BOT_TOKEN\s*=\s*"([^"]+)"', txt)
        cm = re.search(r'TG_CHAT_ID\s*=\s*"([^"]+)"', txt)
        if tm and "YOUR_" not in tm.group(1) and tm.group(1).strip(): TG_BOT_TOKEN = tm.group(1).strip()
        if cm and "YOUR_" not in cm.group(1) and cm.group(1).strip(): TG_CHAT_ID = cm.group(1).strip()

if not TG_BOT_TOKEN or not TG_CHAT_ID:
    print("❌ Token athava Chat ID siglilla! Illi enter madu:")
    TG_BOT_TOKEN = input("Enter TG_BOT_TOKEN: ").strip()
    TG_CHAT_ID = input("Enter TG_CHAT_ID: ").strip()

# Test Telegram directly from Termux first!
try:
    test_url = f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage?chat_id={urllib.parse.quote(TG_CHAT_ID)}&text={urllib.parse.quote('✅ SPARK EM Bot Connected!')}"
    res = urllib.request.urlopen(test_url, timeout=8).read().decode("utf-8")
    print("✅ TELEGRAM TEST SUCCESS! Ninna Telegram check madu!")
except Exception as e:
    print("⚠️ TELEGRAM ERROR:", e)
    print("👉 BotFather token sari idya & ninna bot ge /start kalsidya check madu!")

# Read current index.html and patch Logout + reliable sendTg
with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Inject real token & chat id
html = re.sub(r'var TG_TOKEN\s*=\s*"[^"]*";', f'var TG_TOKEN = "{TG_BOT_TOKEN}";', html)
html = re.sub(r'var TG_CHAT_ID\s*=\s*"[^"]*";', f'var TG_CHAT_ID = "{TG_CHAT_ID}";', html)

# 2. Make sendTg ultra-reliable inside iframe
old_tg_fn = re.search(r'function sendTg\(msg\)\{.*?\}', html, flags=re.S)
new_tg_fn = '''function sendTg(msg){
    if(!TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    var url = "https://api.telegram.org/bot" + TG_TOKEN + "/sendMessage?chat_id=" + encodeURIComponent(TG_CHAT_ID) + "&text=" + encodeURIComponent(msg);
    try { fetch(url).catch(function(){ var i = new Image(); i.src = url; }); }
    catch(e) { var i = new Image(); i.src = url; }
  }'''
if old_tg_fn:
    html = html.replace(old_tg_fn.group(0), new_tg_fn, 1)

# 3. Add Logout button inside Profile modal if not already present
if 'id="spLogoutBtn"' not in html:
    logout_btn = '''
      <button id="spLogoutBtn" class="sp-btn" style="width:100%;background:#fee2e2;color:#dc2626;margin-top:4px;" onclick="sparkLogout()">🚪 Logout / Switch Role</button>
    </div>
  </div>
</div>

<!-- ATTENDANCE MODAL -->'''
    html = html.replace('    </div>\n  </div>\n</div>\n\n<!-- ATTENDANCE MODAL -->', logout_btn, 1)

# 4. Add sparkLogout() JS function
if 'window.sparkLogout' not in html:
    logout_js = '''
  window.sparkLogout = function(){
    localStorage.removeItem(K_DONE);
    localStorage.removeItem(K_ROLE);
    sessionStorage.removeItem("spark_tg_sent");
    document.getElementById("profModal").style.display = "none";
    document.getElementById("attFabBtn").style.display = "none";
    document.getElementById("obNameInp").value = getName() === "Student" ? "" : getName();
    document.getElementById("obErr").textContent = "";
    pickObRole("student");
    document.getElementById("obModal").style.display = "flex";
  };
'''
    html = html.replace('window.openProfileModal =', logout_js + '\n  window.openProfileModal =', 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Logout button + fix Telegram alerts" && git push')
print("🚀 LOGOUT + TELEGRAM FIX PUSHED!")
