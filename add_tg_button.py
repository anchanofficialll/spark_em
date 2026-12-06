import base64, json, os, re

# Read real token & chat id
txt = open("update_spark_tg.py", "r", encoding="utf-8").read()
tm = re.search(r'TG_BOT_TOKEN\s*=\s*"(\d+:[^"]+)"', txt)
cm = re.search(r'TG_CHAT_ID\s*=\s*"(-?\d+)"', txt)
TG_BOT_TOKEN = tm.group(1) if tm else input("Enter TG_BOT_TOKEN: ").strip()
TG_CHAT_ID = cm.group(1) if cm else input("Enter TG_CHAT_ID: ").strip()

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Add sendTgRequest helper with inline Verify button
btn_helper = r'''
  function sendTgVerifyBtn(name, uid){
    if(!TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    var msg = "🔔 Teacher Verification Request!\n👤 Name: " + name + "\n🆔 ID: " + uid + "\n\nApprove madoke kelagina button tap madu:";
    var markup = JSON.stringify({
      inline_keyboard: [[
        { text: "✅ Verify Teacher", callback_data: "VERIFY_" + uid }
      ]]
    });
    var url = "https://api.telegram.org/bot" + TG_TOKEN + "/sendMessage?chat_id=" + encodeURIComponent(TG_CHAT_ID) + "&text=" + encodeURIComponent(msg) + "&reply_markup=" + encodeURIComponent(markup);
    try { fetch(url, {mode:"no-cors"}).catch(function(){ var i = new Image(); i.src = url; }); }
    catch(e) { var i = new Image(); i.src = url; }
  }
'''

if "function sendTgVerifyBtn" not in html:
    html = html.replace("function getUid(){", btn_helper + "\n  function getUid(){", 1)

# 2. Update finishOnboarding & reqTeacherAccess to send the Verify Button
html = re.sub(
    r'sendTg\("🔔 Teacher Verification Request!.*?\);',
    'sendTgVerifyBtn(name, uid);',
    html,
    count=1
)
html = re.sub(
    r'sendTg\("🔔 Teacher Verification Request!.*?\);',
    'sendTgVerifyBtn(getName(), getUid());',
    html,
    count=1
)

# 3. Replace checkTgApproval to check Inline Button click via getUpdates
old_check = re.search(r'window\.checkTgApproval = function\(showMsg\)\{.*?\n  \};', html, flags=re.S)
new_check = r'''window.checkTgApproval = function(showMsg){
    if(!TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    var msgEl = document.getElementById("mamVerifyMsg");
    if(showMsg && msgEl){ msgEl.style.color = "#2563eb"; msgEl.textContent = "Checking with Admin..."; }

    fetch("https://api.telegram.org/bot" + TG_TOKEN + "/getUpdates")
      .then(function(r){ return r.json(); })
      .then(function(data){
        var updates = (data && data.result) ? data.result : [];
        var target = "VERIFY_" + getUid().toUpperCase();
        var matched = null;

        for(var i = updates.length - 1; i >= 0; i--){
          var cb = updates[i].callback_query;
          if(cb && cb.data && cb.data.toUpperCase() === target){
            matched = cb;
            break;
          }
        }

        if(matched){
          if(getRole() !== "mam"){
            localStorage.setItem(K_ROLE, "mam");
            refreshUI();
            playDecentChime();
            // Stop Telegram button spinner & update bot message to Approved
            fetch("https://api.telegram.org/bot" + TG_TOKEN + "/answerCallbackQuery?callback_query_id=" + encodeURIComponent(matched.id) + "&text=" + encodeURIComponent("✅ Teacher Verified!"), {mode:"no-cors"});
            if(matched.message && matched.message.message_id){
              var doneTxt = "✅ Teacher Verified!\n👤 Name: " + getName() + "\n🆔 ID: " + getUid();
              fetch("https://api.telegram.org/bot" + TG_TOKEN + "/editMessageText?chat_id=" + encodeURIComponent(TG_CHAT_ID) + "&message_id=" + matched.message.message_id + "&text=" + encodeURIComponent(doneTxt), {mode:"no-cors"});
            }
          }
          if(showMsg && msgEl){ msgEl.style.color = "#15803d"; msgEl.textContent = "✅ Verified! Attendance Unlocked."; }
        }else{
          if(showMsg && msgEl){ msgEl.style.color = "#d97706"; msgEl.textContent = "⏳ Waiting for Admin to tap Verify in Telegram."; }
        }
      })
      .catch(function(){
        if(showMsg && msgEl){ msgEl.style.color = "#dc2626"; msgEl.textContent = "Check internet connection."; }
      });
  };'''

if old_check:
    html = html.replace(old_check.group(0), new_check, 1)

# Ensure real token & chat id are set
html = re.sub(r'var TG_TOKEN\s*=\s*"[^"]*";', f'var TG_TOKEN = "{TG_BOT_TOKEN}";', html)
html = re.sub(r'var TG_CHAT_ID\s*=\s*"[^"]*";', f'var TG_CHAT_ID = "{TG_CHAT_ID}";', html)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Telegram inline Verify Teacher button" && git push')
print("🚀 TELEGRAM VERIFY BUTTON PUSHED!")
