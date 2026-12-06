import base64, json, os, re

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Hide mamVerifyBox for Students (show ONLY for pending_mam)
old_stu_branch = '''      badge.className = "sp-badge b-stu";
      badge.textContent = "🎓 Student";
      document.getElementById("mamVerifyBox").style.display = "block";'''

new_stu_branch = '''      badge.className = "sp-badge b-stu";
      badge.textContent = "🎓 Student";
      document.getElementById("mamVerifyBox").style.display = "none";'''

html = html.replace(old_stu_branch, new_stu_branch, 1)

# 2. Only auto-check approval if role === "pending_mam" (NOT for students)
html = html.replace(
    'if(getRole() !== "mam") checkTgApproval(false);',
    'if(getRole() === "pending_mam") checkTgApproval(false);'
)

# 3. Replace sendTgVerifyBtn to use a fresh one-time request key
old_btn_fn = re.search(r'function sendTgVerifyBtn\(name, uid\)\{.*?\n  \}', html, flags=re.S)
new_btn_fn = r'''function sendTgVerifyBtn(name, uid){
    if(!TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    var reqKey = uid.toUpperCase() + "_" + Math.floor(1000 + Math.random() * 9000);
    localStorage.setItem("spark_req_key_v1", reqKey);
    var msg = "🔔 Teacher Verification Request!\n👤 Name: " + name + "\n🆔 ID: " + uid + "\n\nApprove madoke kelagina button tap madu:";
    var markup = JSON.stringify({
      inline_keyboard: [[
        { text: "✅ Verify Teacher", callback_data: "VERIFY_" + reqKey }
      ]]
    });
    var url = "https://api.telegram.org/bot" + TG_TOKEN + "/sendMessage?chat_id=" + encodeURIComponent(TG_CHAT_ID) + "&text=" + encodeURIComponent(msg) + "&reply_markup=" + encodeURIComponent(markup);
    try { fetch(url, {mode:"no-cors"}).catch(function(){ var i = new Image(); i.src = url; }); }
    catch(e) { var i = new Image(); i.src = url; }
  }'''

if old_btn_fn:
    html = html.replace(old_btn_fn.group(0), new_btn_fn, 1)

# 4. Strict checkTgApproval: only approves pending_mam with exact matching one-time reqKey
old_check_fn = re.search(r'window\.checkTgApproval = function\(showMsg\)\{.*?\n  \};', html, flags=re.S)
new_check_fn = r'''window.checkTgApproval = function(showMsg){
    if(getRole() !== "pending_mam") return;
    if(!TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    var reqKey = localStorage.getItem("spark_req_key_v1") || "";
    var msgEl = document.getElementById("mamVerifyMsg");
    if(!reqKey){
      if(showMsg && msgEl){ msgEl.style.color = "#d97706"; msgEl.textContent = "First tap Request Access."; }
      return;
    }
    if(showMsg && msgEl){ msgEl.style.color = "#2563eb"; msgEl.textContent = "Checking with Admin..."; }

    fetch("https://api.telegram.org/bot" + TG_TOKEN + "/getUpdates")
      .then(function(r){ return r.json(); })
      .then(function(data){
        var updates = (data && data.result) ? data.result : [];
        var target = "VERIFY_" + reqKey.toUpperCase();
        var matched = null;
        var matchedUpdId = 0;

        for(var i = updates.length - 1; i >= 0; i--){
          var cb = updates[i].callback_query;
          if(cb && cb.data && cb.data.toUpperCase() === target){
            matched = cb;
            matchedUpdId = updates[i].update_id;
            break;
          }
        }

        if(matched){
          localStorage.setItem(K_ROLE, "mam");
          localStorage.removeItem("spark_req_key_v1");
          refreshUI();
          playDecentChime();
          fetch("https://api.telegram.org/bot" + TG_TOKEN + "/answerCallbackQuery?callback_query_id=" + encodeURIComponent(matched.id) + "&text=" + encodeURIComponent("✅ Teacher Verified!"), {mode:"no-cors"});
          if(matchedUpdId){
            fetch("https://api.telegram.org/bot" + TG_TOKEN + "/getUpdates?offset=" + (matchedUpdId + 1), {mode:"no-cors"});
          }
          if(matched.message && matched.message.message_id){
            var doneTxt = "✅ Teacher Verified!\n👤 Name: " + getName() + "\n🆔 ID: " + getUid();
            fetch("https://api.telegram.org/bot" + TG_TOKEN + "/editMessageText?chat_id=" + encodeURIComponent(TG_CHAT_ID) + "&message_id=" + matched.message.message_id + "&text=" + encodeURIComponent(doneTxt), {mode:"no-cors"});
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

if old_check_fn:
    html = html.replace(old_check_fn.group(0), new_check_fn, 1)

# 5. Clear old reqKey on Logout too
html = html.replace(
    'localStorage.removeItem(K_ROLE);',
    'localStorage.removeItem(K_ROLE);\n    localStorage.removeItem("spark_req_key_v1");'
)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Strict Teacher-only verify box + one-time request token" && git push')
print("🚀 STRICT TEACHER VERIFY PUSHED!")
