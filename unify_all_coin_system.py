import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_SPEND_FEATURE_ENGINE_START -->.*?<!-- SPARK_SPEND_FEATURE_ENGINE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_ALL_COIN_SYSTEM_START -->.*?<!-- SPARK_ALL_COIN_SYSTEM_END -->', '', html, flags=re.S)

all_coin_block = r"""
<!-- SPARK_ALL_COIN_SYSTEM_START -->
<script>
(function(){
  var ALL_COIN_KEY = "spark_em_all_coins_v1";
  var SHOP_KEY = "spark_em_shop_state_v4";
  var LAST_DOM_KEY = "spark_em_last_dom_coins_v1";

  function readJson(k, fb){
    try { return JSON.parse(localStorage.getItem(k) || JSON.stringify(fb)); }
    catch(e){ return fb; }
  }
  function writeJson(k, v){
    try { localStorage.setItem(k, JSON.stringify(v)); }
    catch(e){}
  }

  function getCoinTextElements(){
    var out = [];
    var els = document.querySelectorAll("span, div, p, strong, b");
    for(var i = 0; i < els.length; i++){
      var el = els[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      if(/^\d+\s*coins?$/i.test((el.textContent || "").trim())){
        out.push(el);
      }
    }
    return out;
  }

  function scanDomCoinNumber(){
    var els = getCoinTextElements();
    for(var i = 0; i < els.length; i++){
      var m = (els[i].textContent || "").trim().match(/^(\d+)\s*coins?$/i);
      if(m && !isNaN(parseInt(m[1], 10))){
        return Math.max(0, parseInt(m[1], 10));
      }
    }
    return null;
  }

  function applyNumberToAllCoinPlaces(val){
    var safe = Math.max(0, parseInt(val || 0, 10) || 0);
    try { localStorage.setItem(ALL_COIN_KEY, String(safe)); } catch(e){}

    // 1. Update every "<n> coins" element in app (next to XP etc.)
    var domEls = getCoinTextElements();
    for(var i = 0; i < domEls.length; i++){
      domEls[i].textContent = domEls[i].textContent.replace(/^\d+/, String(safe));
    }

    // 2. Update Coin Shop header label
    var shopBal = document.getElementById("sparkShopBalText");
    if(shopBal){
      shopBal.textContent = "Available Coins: " + safe;
    }

    // 3. Update Shop state coins
    var st = readJson(SHOP_KEY, { coins: safe, unlocked: ["th_cream"], equipped: { Themes: "th_cream" } });
    st.coins = safe;
    writeJson(SHOP_KEY, st);

    // 4. Update any coin fields in other localStorage keys
    try {
      for(var k = 0; k < localStorage.length; k++){
        var key = localStorage.key(k);
        if(!key || key === ALL_COIN_KEY || key === SHOP_KEY || key === LAST_DOM_KEY) continue;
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

    return safe;
  }

  function syncAllCoinsBidirectional(){
    var saved = localStorage.getItem(ALL_COIN_KEY);
    var hasSaved = (saved !== null && saved !== "" && !isNaN(Number(saved)));
    var currentAll = hasSaved ? Math.max(0, parseInt(saved, 10)) : 0;

    var domVal = scanDomCoinNumber();
    var prevDomRaw = localStorage.getItem(LAST_DOM_KEY);
    var prevDom = (prevDomRaw !== null && !isNaN(Number(prevDomRaw))) ? parseInt(prevDomRaw, 10) : null;

    if(domVal !== null){
      // If user earned new coins in app (e.g. from quiz), raise ALL coins
      if(prevDom !== null && domVal > prevDom){
        var earnedDiff = domVal - prevDom;
        currentAll = currentAll + earnedDiff;
      } else if(!hasSaved){
        currentAll = domVal;
      }
      try { localStorage.setItem(LAST_DOM_KEY, String(currentAll)); } catch(e){}
    }

    return applyNumberToAllCoinPlaces(currentAll);
  }

  window.__sparkGetAllCoins = function(){
    return syncAllCoinsBidirectional();
  };

  window.__sparkSpendAllCoins = function(cost){
    var amount = Math.max(0, parseInt(cost || 0, 10) || 0);
    var cur = syncAllCoinsBidirectional();
    if(cur < amount) return { ok: false, coins: cur };
    var left = Math.max(0, cur - amount);
    try { localStorage.setItem(LAST_DOM_KEY, String(left)); } catch(e){}
    applyNumberToAllCoinPlaces(left);
    return { ok: true, coins: left };
  };

  syncAllCoinsBidirectional();
  setTimeout(syncAllCoinsBidirectional, 200);
  setInterval(syncAllCoinsBidirectional, 750);
})();
</script>
<!-- SPARK_ALL_COIN_SYSTEM_END -->
"""

# Connect Shop buy & balance directly to window.__sparkGetAllCoins and window.__sparkSpendAllCoins
html = html.replace(
    "var cur = getShopState(); cur.coins = (window.__sparkGetCoinsV5 ? window.__sparkGetCoinsV5() : cur.coins);",
    "var cur = getShopState(); cur.coins = (window.__sparkGetAllCoins ? window.__sparkGetAllCoins() : cur.coins);"
)
html = html.replace(
    "var res = window.__sparkSpendCoinsV5 ? window.__sparkSpendCoinsV5(item.price) : { ok: true, coins: Math.max(0, cur.coins - item.price) };\n          if(!res.ok) return;\n          cur.coins = res.coins;\n          writeJson(SHOP_KEY, cur);\n          if(window.__sparkApplyShopEffectsV5) window.__sparkApplyShopEffectsV5(cur);",
    "var res = window.__sparkSpendAllCoins ? window.__sparkSpendAllCoins(item.price) : { ok: true, coins: Math.max(0, cur.coins - item.price) };\n          if(!res.ok) return;\n          cur.coins = res.coins;\n          writeJson(SHOP_KEY, cur);\n          if(window.__sparkApplyShopEffectsV5) window.__sparkApplyShopEffectsV5(cur);"
)
html = html.replace(
    "var c = getVaultCoins();\n    var bal = document.getElementById(\"sparkShopBalText\");\n    if(bal) bal.textContent = \"Available Coins: \" + c;",
    "var c = (window.__sparkGetAllCoins ? window.__sparkGetAllCoins() : getVaultCoins());\n    var bal = document.getElementById(\"sparkShopBalText\");\n    if(bal) bal.textContent = \"Available Coins: \" + c;"
)

if "</body>" in html:
    html = html.replace("</body>", all_coin_block + "\n</body>", 1)
else:
    html = html + all_coin_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Unify coin system across XP card, Theme Shop, storage, and quiz earnings/spending" && git push')
print("ALL COIN SYSTEM UNIFIED & PUSHED! v=", ver)
