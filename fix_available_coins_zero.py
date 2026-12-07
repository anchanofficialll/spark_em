import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_FIX_COINS_ZERO_START -->.*?<!-- SPARK_FIX_COINS_ZERO_END -->', '', html, flags=re.S)

coins_zero_fix = r"""
<!-- SPARK_FIX_COINS_ZERO_START -->
<script>
(function(){
  var SHOP_KEY = "spark_em_unified_shop_v1";

  function readCoinsNearXpInDom(){
    // 1. Direct match like "33 coins" in leaf or container text
    var els = Array.prototype.slice.call(document.querySelectorAll("span, div, p, strong, b, button, a"));
    for(var i = 0; i < els.length; i++){
      var el = els[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      var txt = (el.innerText || el.textContent || "").trim();
      if(txt.length > 40) continue;
      var m = txt.match(/(?:^|\b)(\d+)\s*coins?\b/i);
      if(m && !isNaN(parseInt(m[1], 10))){
        var val = parseInt(m[1], 10);
        if(val > 0) return val;
      }
    }

    // 2. Look around "XP" elements for a sibling/parent showing coin count
    for(var j = 0; j < els.length; j++){
      var xel = els[j];
      if(!xel || !xel.closest) continue;
      if(xel.closest("#sparkShopModalBg") || xel.closest("#sparkSecretModalBg")) continue;
      var xtxt = (xel.innerText || xel.textContent || "").trim();
      if(/\b\d+\s*xp\b/i.test(xtxt)){
        var parent = xel.parentElement;
        if(parent){
          var ptxt = (parent.innerText || parent.textContent || "").trim();
          var pm = ptxt.match(/(\d+)\s*coins?/i);
          if(pm && !isNaN(parseInt(pm[1], 10)) && parseInt(pm[1], 10) > 0){
            return parseInt(pm[1], 10);
          }
        }
      }
    }

    // 3. Check localStorage keys
    var keys = ["spark_coins", "coins", "sparkEmCoins", "userCoins", "spark_em_coins"];
    for(var k = 0; k < keys.length; k++){
      var raw = localStorage.getItem(keys[k]);
      if(raw !== null && raw !== "" && !isNaN(Number(raw)) && Number(raw) > 0){
        return parseInt(raw, 10);
      }
    }

    return 0;
  }

  function forceSyncShopCoins(){
    var domCoins = readCoinsNearXpInDom();
    var st = null;
    try {
      st = JSON.parse(localStorage.getItem(SHOP_KEY) || "null");
    } catch(e){}

    if(!st || typeof st !== "object"){
      st = { coins: domCoins, unlocked: ["th_cream"], equipped: { Themes: "th_cream" } };
    }
    st.unlocked = Array.isArray(st.unlocked) ? st.unlocked : ["th_cream"];
    st.equipped = (st.equipped && typeof st.equipped === "object") ? st.equipped : { Themes: "th_cream" };

    if(domCoins > 0 && st.unlocked.length <= 1){
      st.coins = domCoins;
    } else if(domCoins > Number(st.coins || 0) && st.unlocked.length <= 1){
      st.coins = domCoins;
    }

    st.coins = Math.max(0, parseInt(st.coins || 0, 10));
    try {
      localStorage.setItem(SHOP_KEY, JSON.stringify(st));
    } catch(e){}

    var bal = document.getElementById("sparkShopBalText");
    if(bal){
      bal.textContent = "Available Coins: " + st.coins;
    }
    return st.coins;
  }

  // Run immediately on clicks and periodically
  document.addEventListener("click", function(){
    setTimeout(forceSyncShopCoins, 50);
  }, true);

  forceSyncShopCoins();
  setInterval(forceSyncShopCoins, 600);
})();
</script>
<!-- SPARK_FIX_COINS_ZERO_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", coins_zero_fix + "\n</body>", 1)
else:
    html = html + coins_zero_fix

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix Available Coins showing 0 by reading XP coin count across DOM and syncing shop balance" && git push')
print("AVAILABLE COINS ZERO FIX PUSHED! v=", ver)
