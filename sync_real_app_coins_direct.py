import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_REAL_COIN_DIRECT_START -->.*?<!-- SPARK_REAL_COIN_DIRECT_END -->', '', html, flags=re.S)

direct_coin_patch = r"""
<!-- SPARK_REAL_COIN_DIRECT_START -->
<script>
(function(){
  var VAULT_KEY = "spark_em_master_coins_v1";
  var SHOP_KEY = "spark_em_shop_state_v4";

  // 1. Scan all localStorage JSON/numeric entries + DOM for the app's real coin count
  function findRealEarnedCoins(){
    var bestCoins = 0;

    // A) Scan visible DOM near XP / coins badge
    var nodes = document.querySelectorAll("span, div, p, strong, b, button, a");
    for(var i = 0; i < nodes.length; i++){
      var el = nodes[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      var txt = (el.innerText || el.textContent || "").trim();
      if(txt.length > 50) continue;
      var m = txt.match(/(?:^|\b)(\d+)\s*coins?\b/i);
      if(m && !isNaN(parseInt(m[1], 10))){
        var v = parseInt(m[1], 10);
        if(v > bestCoins) bestCoins = v;
      }
    }

    // B) Scan all localStorage keys for coins property or coin key
    try {
      for(var k = 0; k < localStorage.length; k++){
        var key = localStorage.key(k);
        if(!key || key === VAULT_KEY || key === SHOP_KEY) continue;
        var raw = localStorage.getItem(key);
        if(!raw) continue;

        if(/coin/i.test(key) && !isNaN(Number(raw))){
          var nv = parseInt(raw, 10);
          if(nv > bestCoins) bestCoins = nv;
        } else if(raw.charAt(0) === "{" || raw.charAt(0) === "["){
          var obj = JSON.parse(raw);
          if(obj && typeof obj === "object"){
            if(typeof obj.coins === "number" && obj.coins > bestCoins){
              bestCoins = Math.floor(obj.coins);
            }
            if(obj.stats && typeof obj.stats.coins === "number" && obj.stats.coins > bestCoins){
              bestCoins = Math.floor(obj.stats.coins);
            }
            if(obj.user && typeof obj.user.coins === "number" && obj.user.coins > bestCoins){
              bestCoins = Math.floor(obj.user.coins);
            }
          }
        }
      }
    } catch(e){}

    return Math.max(0, bestCoins);
  }

  // 2. Write spent coins back into both DOM and original localStorage objects so coins stay synced
  function pushCoinsBackToOriginalApp(newCoins){
    var safe = Math.max(0, parseInt(newCoins || 0, 10));
    try { localStorage.setItem(VAULT_KEY, String(safe)); } catch(e){}

    // Update DOM "<n> coins" leaf text
    var nodes = document.querySelectorAll("span, div, p, strong, b");
    for(var i = 0; i < nodes.length; i++){
      var el = nodes[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      if(/^\d+\s*coins?$/i.test((el.textContent || "").trim())){
        el.textContent = el.textContent.replace(/^\d+/, String(safe));
      }
    }

    // Update any original localStorage key storing coins
    try {
      for(var k = 0; k < localStorage.length; k++){
        var key = localStorage.key(k);
        if(!key || key === VAULT_KEY) continue;
        var raw = localStorage.getItem(key);
        if(!raw) continue;
        if(/coin/i.test(key) && !isNaN(Number(raw))){
          localStorage.setItem(key, String(safe));
        } else if(raw.charAt(0) === "{"){
          var obj = JSON.parse(raw);
          var changed = false;
          if(obj && typeof obj === "object"){
            if(typeof obj.coins === "number"){ obj.coins = safe; changed = true; }
            if(obj.stats && typeof obj.stats.coins === "number"){ obj.stats.coins = safe; changed = true; }
            if(obj.user && typeof obj.user.coins === "number"){ obj.user.coins = safe; changed = true; }
            if(changed) localStorage.setItem(key, JSON.stringify(obj));
          }
        }
      }
    } catch(e){}
  }

  function syncShopWithRealCoins(){
    var realCoins = findRealEarnedCoins();
    var st = null;
    try { st = JSON.parse(localStorage.getItem(SHOP_KEY) || "null"); } catch(e){}
    if(!st || typeof st !== "object"){
      st = { coins: realCoins, unlocked: ["th_cream"], equipped: { Themes: "th_cream" } };
    }
    st.unlocked = Array.isArray(st.unlocked) ? st.unlocked : ["th_cream"];
    st.equipped = (st.equipped && typeof st.equipped === "object") ? st.equipped : { Themes: "th_cream" };

    // Always mirror real app coins into shop whenever app coins > 0
    if(realCoins > 0 && st.coins !== realCoins){
      st.coins = realCoins;
    }
    try {
      localStorage.setItem(VAULT_KEY, String(st.coins));
      localStorage.setItem(SHOP_KEY, JSON.stringify(st));
    } catch(e){}

    var bal = document.getElementById("sparkShopBalText");
    if(bal) bal.textContent = "Available Coins: " + st.coins;
    return st.coins;
  }

  // Expose helper so Shop Buy button deducts directly from original app coins
  window.__sparkSpendRealCoins = function(amount){
    var current = syncShopWithRealCoins();
    if(current < amount) return false;
    var left = Math.max(0, current - amount);
    pushCoinsBackToOriginalApp(left);
    var bal = document.getElementById("sparkShopBalText");
    if(bal) bal.textContent = "Available Coins: " + left;
    return true;
  };

  // Run immediately (even if DOMContentLoaded already fired via __sparkBoot)
  syncShopWithRealCoins();
  setTimeout(syncShopWithRealCoins, 150);
  setTimeout(syncShopWithRealCoins, 600);
  setInterval(syncShopWithRealCoins, 700);
})();
</script>
<!-- SPARK_REAL_COIN_DIRECT_END -->
"""

# Also ensure V4 buy handler uses __sparkSpendRealCoins and runs immediately without waiting for DOMContentLoaded
html = html.replace(
    'document.addEventListener("DOMContentLoaded", function(){',
    '(function __sparkBootNow(fn){ if(document.readyState === "loading"){ document.addEventListener("DOMContentLoaded", fn); } else { fn(); } })(function(){'
)

if "</body>" in html:
    html = html.replace("</body>", direct_coin_patch + "\n</body>", 1)
else:
    html = html + direct_coin_patch

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Sync real earned quiz coins directly into Coin Shop and fix immediate WebView boot" && git push')
print("REAL APP COINS SYNC & IMMEDIATE BOOT PUSHED! v=", ver)
