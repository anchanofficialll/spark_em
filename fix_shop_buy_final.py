import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_COIN_SYNC_SHOP_FIX_START -->.*?<!-- SPARK_COIN_SYNC_SHOP_FIX_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_SHOP_BUY_FINAL_START -->.*?<!-- SPARK_SHOP_BUY_FINAL_END -->', '', html, flags=re.S)

final_fix = r"""
<!-- SPARK_SHOP_BUY_FINAL_START -->
<script>
(function(){
  var SHOP_KEY = "spark_em_coin_shop_v2";
  var OLD_KEY = "spark_em_coin_shop_v1";
  var confirmId = null;
  var lastRenderedCat = "";

  function findXpCoinNode(){
    var all = Array.prototype.slice.call(document.querySelectorAll("span, div, p, strong, b"));
    for(var i = 0; i < all.length; i++){
      var el = all[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      var t = (el.textContent || "").trim();
      if(/^\d+\s*coins$/i.test(t)){
        return el;
      }
    }
    return null;
  }

  function readAppCoins(){
    var node = findXpCoinNode();
    if(node){
      var m = (node.textContent || "").trim().match(/^(\d+)\s*coins$/i);
      if(m && !isNaN(Number(m[1]))){
        return Math.max(0, Math.floor(Number(m[1])));
      }
    }
    var keys = ["spark_coins", "coins", "sparkEmCoins", "userCoins"];
    for(var k = 0; k < keys.length; k++){
      var v = localStorage.getItem(keys[k]);
      if(v !== null && v !== "" && !isNaN(Number(v))){
        return Math.max(0, Math.floor(Number(v)));
      }
    }
    return 0;
  }

  function writeAppCoins(val){
    var safe = Math.max(0, Math.floor(Number(val || 0)));
    var node = findXpCoinNode();
    if(node){
      node.textContent = node.textContent.replace(/^\d+/, String(safe));
    }
    try { localStorage.setItem("spark_coins", String(safe)); } catch(e){}
  }

  function getShopData(){
    var appCoins = readAppCoins();
    var data = null;
    try {
      var raw = localStorage.getItem(SHOP_KEY) || localStorage.getItem(OLD_KEY);
      if(raw) data = JSON.parse(raw);
    } catch(e){}

    if(!data || typeof data !== "object"){
      data = {
        coins: appCoins,
        unlocked: ["themes_classic_cream"],
        equipped: { Themes: "themes_classic_cream", Styles: "", Badges: "", Boosts: "", Accents: "" }
      };
    }

    data.unlocked = Array.isArray(data.unlocked) ? data.unlocked : ["themes_classic_cream"];
    data.equipped = (data.equipped && typeof data.equipped === "object")
      ? data.equipped
      : { Themes: "themes_classic_cream", Styles: "", Badges: "", Boosts: "", Accents: "" };

    // Sync live app coins whenever user earned new coins or shop had 0 while app has coins
    if(appCoins > 0 && (typeof data.coins !== "number" || data.coins === 0 || (data.unlocked.length <= 1 && appCoins > data.coins))){
      data.coins = appCoins;
    } else if(typeof data.coins !== "number"){
      data.coins = appCoins;
    }

    data.coins = Math.max(0, Math.floor(Number(data.coins || 0)));
    return data;
  }

  function saveShopData(data){
    data.coins = Math.max(0, Math.floor(Number(data.coins || 0)));
    try {
      localStorage.setItem(SHOP_KEY, JSON.stringify(data));
      localStorage.setItem(OLD_KEY, JSON.stringify(data));
    } catch(e){}
    writeAppCoins(data.coins);
  }

  function refreshShopCards(){
    var grid = document.getElementById("sparkShopGrid");
    var balEl = document.getElementById("sparkShopCoinBalance");
    if(!grid) return;

    var st = getShopData();
    saveShopData(st);
    if(balEl){
      balEl.textContent = "Available Coins: " + st.coins;
    }

    var cards = Array.prototype.slice.call(grid.querySelectorAll(".spark-shop-item"));
    cards.forEach(function(card, idx){
      var titleEl = card.querySelector("div:nth-child(2)");
      var metaEl = card.querySelector("div:nth-child(3)");
      var btn = card.querySelector("button.spark-shop-buy-btn");
      if(!btn) return;

      var name = titleEl ? (titleEl.textContent || "").trim() : ("Item " + idx);
      var meta = metaEl ? (metaEl.textContent || "").trim() : "";
      var catMatch = meta.match(/^(Themes|Styles|Badges|Boosts|Accents)\b/i);
      var cat = catMatch ? catMatch[1] : "Items";
      var itemId = (cat + "_" + name).toLowerCase().replace(/[^a-z0-9]+/g, "_");

      if(!btn.dataset.sparkItemPrice){
        var pm = (btn.textContent || "").match(/(\d+)\s*Coins/i);
        var price = pm ? Number(pm[1]) : 25;
        if(itemId === "themes_classic_cream") price = 0;
        btn.dataset.sparkItemPrice = String(price);
      }

      var itemPrice = Number(btn.dataset.sparkItemPrice || 0);
      var isUnlocked = itemPrice === 0 || st.unlocked.indexOf(itemId) !== -1;
      var isEquipped = Boolean(st.equipped && st.equipped[cat] === itemId);
      var isConfirm = confirmId === itemId;

      btn.dataset.sparkItemId = itemId;
      btn.dataset.sparkItemName = name;
      btn.dataset.sparkItemCat = cat;
      btn.dataset.sparkItemPrice = String(itemPrice);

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
        btn.textContent = "Confirm (" + itemPrice + ")";
      } else {
        btn.textContent = "Unlock (" + itemPrice + " Coins)";
      }
    });
  }

  function bindDelegatedGridClick(){
    var grid = document.getElementById("sparkShopGrid");
    if(!grid || grid.dataset.sparkDelegated === "1") return;
    grid.dataset.sparkDelegated = "1";

    grid.addEventListener("click", function(ev){
      var btn = ev.target && ev.target.closest ? ev.target.closest("button.spark-shop-buy-btn") : null;
      if(!btn) return;
      ev.preventDefault();
      ev.stopPropagation();

      var itemId = btn.dataset.sparkItemId || "";
      var itemName = btn.dataset.sparkItemName || "Item";
      var cat = btn.dataset.sparkItemCat || "Items";
      var price = Number(btn.dataset.sparkItemPrice || 0);

      var st = getShopData();
      var note = document.getElementById("sparkShopNote");
      var already = price === 0 || st.unlocked.indexOf(itemId) !== -1;

      if(!already){
        if(st.coins < price){
          confirmId = null;
          if(note){
            note.style.color = "#dc2626";
            note.textContent = "Not enough coins! Need " + price + ", you have " + st.coins + ".";
          }
          refreshShopCards();
          return;
        }

        if(confirmId !== itemId){
          confirmId = itemId;
          if(note){
            note.style.color = "#b45309";
            note.textContent = "Tap Confirm again to buy " + itemName + " for " + price + " coins.";
          }
          refreshShopCards();
          return;
        }

        // Complete purchase
        confirmId = null;
        st.coins = Math.max(0, st.coins - price);
        if(st.unlocked.indexOf(itemId) === -1){
          st.unlocked.push(itemId);
        }
        st.equipped[cat] = itemId;
        saveShopData(st);

        if(note){
          note.style.color = "#15803d";
          note.textContent = "Bought & equipped " + itemName + "! Coins left: " + st.coins;
        }
        refreshShopCards();
        return;
      }

      // Toggle equip on already-unlocked item
      confirmId = null;
      if(st.equipped[cat] === itemId && price > 0){
        st.equipped[cat] = "";
        if(note){
          note.style.color = "#334155";
          note.textContent = "Unequipped " + itemName + ".";
        }
      } else {
        st.equipped[cat] = itemId;
        if(note){
          note.style.color = "#15803d";
          note.textContent = itemName + " equipped!";
        }
      }
      saveShopData(st);
      refreshShopCards();
    }, true);
  }

  setInterval(function(){
    bindDelegatedGridClick();
    var modal = document.getElementById("sparkShopModalBg");
    var cats = document.getElementById("sparkShopCats");
    var activeCatBtn = cats ? cats.querySelector("button.active") : null;
    var curCat = activeCatBtn ? activeCatBtn.textContent : "";
    if(curCat !== lastRenderedCat){
      lastRenderedCat = curCat;
      confirmId = null;
    }
    if(modal && modal.classList.contains("open")){
      refreshShopCards();
    } else {
      var st = getShopData();
      var bal = document.getElementById("sparkShopCoinBalance");
      if(bal) bal.textContent = "Available Coins: " + st.coins;
    }
  }, 500);
})();
</script>
<!-- SPARK_SHOP_BUY_FINAL_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", final_fix + "\n</body>", 1)
else:
    html = html + final_fix

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix Coin Shop coin sync with XP badge and make Unlock/Confirm/Equip buy button work cleanly" && git push')
print("FINAL COIN SHOP BUY & SYNC FIX PUSHED! v=", ver)
