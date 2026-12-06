import base64, json, os, re

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Hide Teacher role card by default
html = html.replace(
    '<div id="obRoleMam" class="ob-role" onclick="pickObRole(\'teacher\')">',
    '<div id="obRoleMam" class="ob-role" style="display:none;" onclick="pickObRole(\'teacher\')">'
)

# 2. Prevent checkTgApproval from wiping /open via offset
html = re.sub(
    r'if\(matchedUpdId\)\{\s*fetch\("https://api\.telegram\.org/bot"\s*\+\s*TG_TOKEN\s*\+\s*"/getUpdates\?offset="\s*\+\s*\(matchedUpdId\s*\+\s*1\),\s*\{mode:"no-cors"\}\);\s*\}',
    '',
    html,
    flags=re.S
)

# 3. Add syncTeacherGate() to read latest /open or /close from Telegram
gate_js = r'''
  window.syncTeacherGate = function(){
    var mamBtn = document.getElementById("obRoleMam");
    if(!mamBtn || !TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    fetch("https://api.telegram.org/bot" + TG_TOKEN + "/getUpdates")
      .then(function(r){ return r.json(); })
      .then(function(data){
        var updates = (data && data.result) ? data.result : [];
        var isOpen = false;
        for(var i = updates.length - 1; i >= 0; i--){
          var m = updates[i].message;
          if(m && m.text && String(m.chat.id) === String(TG_CHAT_ID)){
            var t = m.text.trim().toLowerCase();
            if(t === "/open"){ isOpen = true; break; }
            if(t === "/close"){ isOpen = false; break; }
          }
        }
        mamBtn.style.display = isOpen ? "block" : "none";
        if(!isOpen && selectedObRole === "teacher") pickObRole("student");
      })
      .catch(function(){ mamBtn.style.display = "none"; });
  };
'''

if "window.syncTeacherGate" not in html:
    html = html.replace("window.sparkLogout = function(){", gate_js + "\n  window.sparkLogout = function(){", 1)

# 4. Call syncTeacherGate() on Logout and on App Start
if "syncTeacherGate();" not in html:
    html = html.replace(
        'document.getElementById("obModal").style.display = "flex";\n  };',
        'document.getElementById("obModal").style.display = "flex";\n    syncTeacherGate();\n  };',
        1
    )
    html = html.replace(
        'refreshUI();',
        'refreshUI();\n  syncTeacherGate();',
        1
    )

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Telegram /open and /close switch for Teacher option" && git push')
print("🚀 TELEGRAM /open & /close SWITCH PUSHED!")
