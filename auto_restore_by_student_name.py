import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_AUTO_NAME_RESTORE_START -->.*?<!-- SPARK_AUTO_NAME_RESTORE_END -->', '', html, flags=re.S)

auto_restore_block = r"""
<!-- SPARK_AUTO_NAME_RESTORE_START -->
<script>
(function(){
  var SHOP_KEY = "spark_em_coin_shop_v1";
  var BY_NAME_KEY = "spark_em_users_by_name_v1";
  var JSONBIN_BIN_ID = "6b141adf75de94618d454e0f";
  var JSONBIN_URL = "https://api.jsonbin.io/v3/b/" + JSONBIN_BIN_ID;

  function readJson(k, fb){
    try { return JSON.parse(localStorage.getItem(k) || JSON.stringify(fb)); }
    catch(e){ return fb; }
  }

  function writeJson(k, v){
    try { localStorage.setItem(k, JSON.stringify(v)); }
    catch(e){}
  }

  function detectActiveStudentName(){
    var keys = ["spark_student_name", "studentName", "sparkStudent", "spark_user_name", "userName"];
    for(var i = 0; i < keys.length; i++){
      var v = localStorage.getItem(keys[i]);
      if(v && String(v).trim()){
        return String(v).trim();
      }
    }
    var txt = (document.body ? document.body.innerText : "");
    var m = txt.match(/Student:\s*([A-Za-z0-9_ .-]{2,30})/i);
    if(m && m[1]) return m[1].trim();
    return "";
  }

  function saveCurrentUserProgress(){
    var name = detectActiveStudentName();
    if(!name) return;
    var norm = name.toLowerCase();
    var shop = readJson(SHOP_KEY, null);
    if(!shop) return;

    var usersMap = readJson(BY_NAME_KEY, {});
    usersMap[norm] = {
      name: name,
      updatedAt: Date.now(),
      shop: shop
    };
    writeJson(BY_NAME_KEY, usersMap);

    if(typeof fetch === "function"){
      fetch(JSONBIN_URL, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ spark_users_v1: usersMap })
      }).catch(function(){});
    }
  }

  function restoreProgressForName(name){
    var clean = String(name || "").trim();
    if(!clean) return false;
    var norm = clean.toLowerCase();

    var usersMap = readJson(BY_NAME_KEY, {});
    if(usersMap[norm] && usersMap[norm].shop){
      writeJson(SHOP_KEY, usersMap[norm].shop);
      var balEl = document.getElementById("sparkShopCoinBalance");
      if(balEl && typeof usersMap[norm].shop.coins === "number"){
        balEl.textContent = "Available Coins: " + usersMap[norm].shop.coins;
      }
      return true;
    }

    if(typeof fetch === "function"){
      fetch(JSONBIN_URL + "/latest")
        .then(function(r){ return r.json(); })
        .then(function(data){
          var rec = data && data.record && data.record.spark_users_v1 && data.record.spark_users_v1[norm];
          if(rec && rec.shop){
            var curMap = readJson(BY_NAME_KEY, {});
            curMap[norm] = rec;
            writeJson(BY_NAME_KEY, curMap);
            writeJson(SHOP_KEY, rec.shop);
            var bal = document.getElementById("sparkShopCoinBalance");
            if(bal && typeof rec.shop.coins === "number"){
              bal.textContent = "Available Coins: " + rec.shop.coins;
            }
          }
        })
        .catch(function(){});
    }
    return false;
  }

  var lastCheckedName = "";
  setInterval(function(){
    var curName = detectActiveStudentName();
    if(curName && curName !== lastCheckedName){
      lastCheckedName = curName;
      restoreProgressForName(curName);
    }
    saveCurrentUserProgress();
  }, 1500);
})();
</script>
<!-- SPARK_AUTO_NAME_RESTORE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", auto_restore_block + "\n</body>", 1)
else:
    html = html + auto_restore_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Auto-save and restore student coins and shop progress by name across reinstalls" && git push')
print("AUTO RESTORE BY STUDENT NAME PUSHED! v=", ver)
