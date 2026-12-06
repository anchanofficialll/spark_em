import base64, json, os, re

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

old_gate = re.search(r'window\.syncTeacherGate = function\(\)\{.*?\n  \};', html, flags=re.S)
new_gate = r'''window.syncTeacherGate = function(){
    var mamBtn = document.getElementById("obRoleMam");
    if(!mamBtn || !TG_TOKEN || TG_TOKEN.indexOf("YOUR_") === 0) return;
    fetch("https://api.telegram.org/bot" + TG_TOKEN + "/getUpdates?offset=-20&_=" + Date.now())
      .then(function(r){ return r.json(); })
      .then(function(data){
        var updates = (data && data.result) ? data.result : [];
        var isOpen = false;
        for(var i = updates.length - 1; i >= 0; i--){
          var m = updates[i].message || updates[i].edited_message;
          if(m && m.text && String(m.chat.id) === String(TG_CHAT_ID)){
            var t = m.text.trim().toLowerCase();
            if(t.indexOf("/open") === 0){ isOpen = true; break; }
            if(t.indexOf("/close") === 0){ isOpen = false; break; }
          }
        }
        mamBtn.style.display = isOpen ? "block" : "none";
        if(!isOpen && selectedObRole === "teacher") pickObRole("student");
      })
      .catch(function(){});
  };
  setInterval(function(){
    var ob = document.getElementById("obModal");
    if(ob && ob.style.display === "flex") syncTeacherGate();
  }, 3000);'''

assert old_gate, "syncTeacherGate not found!"
html = html.replace(old_gate.group(0), new_gate, 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix /open switch with offset=-20 and live 3s sync" && git push')
print("🚀 /open SWITCH FIXED & PUSHED!")
