import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_COIN_SYNC_SHOP_FIX_START -->.*?<!-- SPARK_COIN_SYNC_SHOP_FIX_END -->', '', html, flags=re.S)

fix_block = r"""
<!-- SPARK_COIN_SYNC_SHOP_FIX_START -->
<script>
(function(){
  var SHOP_KEY = "spark_em_coin_shop_v2";
  var OLD_SHOP_KEY = "spark_em_coin_shop_v1";
  var COIN_KEYS = ["spark_coins", "coins", "sparkEmCoins", "userCoins", "spark_em_coins"];
  var confirmTargetId = null;

  function readLiveCoinsFromApp(){
    // 1. Check direct DOM near XP / coins badge first
    var allNodes = Array.prototype.slice.call(document.querySelectorAll("span, div, p, strong, b, button"));
    for(var i = 0; i < allNodes.length; i++){
      var el = allNodes[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      var txt = (el.innerText || el.textContent || "").trim();
      var m = txt.match(/^(\d+)\s*coins$/i);
      if(m && !isNaN(Number(m[1]))){
        return Math.max(0, Math.floor(Number(m[1])));
      }
    }

    // 2. Check known localStorage keys
    for(var k = 0; k < COIN_KEYS.length; k++){
      var raw = localStorage.getItem(COIN_KEYS[k]);
      if(raw !== null && raw !== "" && !isNaN(Number(raw))){
        return Math.max(0, Math.floor(Number(raw)));
      }
    }

    // 3. Fallback scan across visible text for "<number> coins"
    var bodyTxt = (document.body && document.body.innerText) ? document.body.innerText : "";
    var bm = bodyTxt.match(/(\d+)\s*coins/i);
    if(bm && !isNaN(Number(bm[1]))){
      return Math.max(0, Math.floor(Number(bm[1])));
    }

    return 0;
  }

  function writeCoinsEverywhere(newCoins){
    var safeCoins = Math.max(0, Math.floor(Number(newCoins || 0)));

    for(var k = 0; k < COIN_KEYS.length; k++){
      try {
        if(localStorage.getItem(COIN_KEYS[k]) !== null){
          localStorage.setItem(COIN_KEYS[k], String(safeCoins));
        }
      } catch(e){}
    }

    try {
      localStorage.setItem("spark_coins", String(safeCoins));
    } catch(e){}

    // Update visible "<n> coins" text next to XP in app UI
    var nodes = Array.prototype.slice.call(document.querySelectorAll("span, div, p, strong, b"));
    for(var i = 0; i < nodes.length; i++){
      var el = nodes[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      var txt = (el.textContent || "").trim();
      if(/^\d+\s*coins$/i.test(txt)){
        el.textContent = txt.replace(/^\d+/, String(safeCoins));
      }
    }
  }

  function getSyncedShopState(){
    var liveCoins = readLiveCoinsFromApp();
    var state = null;

    try {
      var raw = localStorage.getItem(SHOP_KEY) || localStorage.getItem(OLD_SHOP_KEY);
      if(raw) state = JSON.parse(raw);
    } catch(e){}

    if(!state || typeof state !== "object"){
      state = {
        coins: liveCoins,
        unlocked: ["th_cream"],
        equipped: { Themes: "th_cream", Styles: "", Badges: "", Boosts: "", Accents: "" }
      };
    }

    state.unlocked = Array.isArray(state.unlocked) ? state.unlocked : ["th_cream"];
    state.equipped = (state.equipped && typeof state.equipped === "object")
      ? state.equipped
      : { Themes: "th_cream", Styles: "", Badges: "", Boosts: "", Accents: "" };

    // Keep shop coin count aligned with live app coins when app has coins
    if(typeof liveCoins === "number" && liveCoins > 0){
      if(typeof state.coins !== "number" || state.coins === 0 || (state.unlocked.length <= 1 && liveCoins !== state.coins)){
        state.coins = liveCoins;
      }
    } else if(typeof state.coins !== "number"){
      state.coins = liveCoins;
    }

    state.coins = Math.max(0, Math.floor(Number(state.coins || 0)));
    try {
      localStorage.setItem(SHOP_KEY, JSON.stringify(state));
      localStorage.setItem(OLD_SHOP_KEY, JSON.stringify(state));
    } catch(e){}

    return state;
  }

  function saveSyncedShopState(state){
    state.coins = Math.max(0, Math.floor(Number(state.coins || 0)));
    try {
      localStorage.setItem(SHOP_KEY, JSON.stringify(state));
      localStorage.setItem(OLD_SHOP_KEY, JSON.stringify(state));
    } catch(e){}
    writeCoinsEverywhere(state.coins);
  }

  function refreshShopBalanceLabel(){
    var st = getSyncedShopState();
    var balEl = document.getElementById("sparkShopCoinBalance");
    if(balEl){
      balEl.textContent = "Available Coins: " + st.coins;
    }
  }

  function wireShopBuyAndEquip(){
    var grid = document.getElementById("sparkShopGrid");
    if(!grid) return;

    var cards = Array.prototype.slice.call(grid.querySelectorAll(".spark-shop-item"));
    var st = getSyncedShopState();
    refreshShopBalanceLabel();

    cards.forEach(function(card, idx){
      var titleEl = card.querySelector("div:nth-child(2)");
      var metaEl = card.querySelector("div:nth-child(3)");
      var btn = card.querySelector("button.spark-shop-buy-btn");
      if(!btn) return;

      var itemName = titleEl ? (titleEl.textContent || "").trim() : ("Item " + idx);
      var metaTxt = metaEl ? (metaEl.textContent || "").trim() : "";
      var catMatch = metaTxt.match(/^(Themes|Styles|Badges|Boosts|Accents)\b/i);
      var catName = catMatch ? catMatch[1] : "Items";
      var itemId = (catName + "_" + itemName).toLowerCase().replace(/[^a-z0-9]+/g, "_");

      if(!btn.dataset.sparkBasePrice){
        var pm = (btn.textContent || "").match(/(\d+)\s*Coins/i);
        var parsedPrice = pm ? Number(pm[1]) : 25;
        if(itemId === "themes_classic_cream") parsedPrice = 0;
        btn.dataset.sparkBasePrice = String(parsedPrice);
      }

      var price = Number(btn.dataset.sparkBasePrice || 0);
      var isUnlocked = price === 0 || st.unlocked.indexOf(itemId) !== -1;
      var isEquipped = Boolean(st.equipped && st.equipped[catName] === itemId);
      var isConfirm = confirmTargetId === itemId;

      btn.classList.remove("confirm-step", "unlocked", "equipped");
      card.classList.remove("equipped");

      if(isEquipped){
        btn.classList.add("equipped");
        card.classList.add("equipped");
        btn.textContent = "Equipped";
      } else if(isUnlocked){
        btn.classList.add("unlocked");
        btn.textContent = "Equip";
      } else if(isConfirm){
        btn.classList.add("confirm-step");
        btn.textContent = "Confirm (" + price + ")";
      } else {
        btn.textContent = "Unlock (" + price + " Coins)";
      }

      btn.onclick = function(ev){
        if(ev && ev.preventDefault) ev.preventDefault();
        if(ev && ev.stopPropagation) ev.stopPropagation();

        var cur = getSyncedShopState();
        var note = document.getElementById("sparkShopNote");
        var unlockedNow = price === 0 || cur.unlocked.indexOf(itemId) !== -1;

        if(!unlockedNow){
          if(cur.coins < price){
            confirmTargetId = null;
            if(note){
              note.style.color = "#dc2626";
              note.textContent = "Need " + price + " coins (Available: " + cur.coins + ").";
            }
            wireShopBuyAndEquip();
            return;
          }

          if(confirmTargetId !== itemId){
            confirmTargetId = itemId;
            if(note){
              note.style.color = "#b45309";
              note.textContent = "Tap Confirm again to buy " + itemName + " (" + price + " coins).";
            }
            wireShopBuyAndEquip();
            return;
          }

          confirmTargetId = null;
          cur.coins = Math.max(0, cur.coins - price);
          if(cur.unlocked.indexOf(itemId) === -1){
            cur.unlocked.push(itemId);
          }
          cur.equipped[catName] = itemId;
          saveSyncedShopState(cur);

          if(note){
            note.style.color = "#15803d";
            note.textContent = "Bought & equipped " + itemName + "! Remaining: " + cur.coins + " coins.";
          }
          wireShopBuyAndEquip();
          return;
        }

        // Toggle equip for unlocked item
        confirmTargetId = null;
        if(cur.equipped[catName] === itemId && price > 0){
          cur.equipped[catName] = "";
          if(note){
            note.style.color = "#334155";
            note.textContent = "Unequipped " + itemName + ".";
          }
        } else {
          cur.equipped[catName] = itemId;
          if(note){
            note.style.color = "#15803d";
            note.textContent = itemName + " equipped!";
          }
        }
        saveSyncedShopState(cur);
        wireShopBuyAndEquip();
      };
    });
  }

  setInterval(function(){
    var modal = document.getElementById("sparkShopModalBg");
    if(modal && modal.classList.contains("open")){
      wireShopBuyAndEquip();
    } else {
      refreshShopBalanceLabel();
    }
  }, 400);
})();
</script>
<!-- SPARK_COIN_SYNC_SHOP_FIX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", fix_block + "\n</body>", 1)
else:
    html = html + fix_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Sync live coins with XP badge across devices and fix Coin Shop buy and equip flow" && git push')
print("COIN SYNC & SHOP BUY FIX PUSHED! v=", ver)
