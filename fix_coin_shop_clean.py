import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_COIN_SHOP_55_START -->.*?<!-- SPARK_COIN_SHOP_55_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_HARD_SHOP_SHUFFLE_START -->.*?<!-- SPARK_HARD_SHOP_SHUFFLE_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_CLEAN_SHOP_V2_START -->.*?<!-- SPARK_CLEAN_SHOP_V2_END -->', '', html, flags=re.S)

clean_shop_block = r"""
<!-- SPARK_CLEAN_SHOP_V2_START -->
<style id="sparkCleanShopV2Css">
  #sparkShopModalBg {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 99998;
    background: rgba(15, 23, 42, 0.82);
    align-items: center;
    justify-content: center;
    padding: 12px;
  }
  #sparkShopModalBg.open {
    display: flex !important;
  }
  #sparkShopCard {
    width: 100%;
    max-width: 480px;
    max-height: 88vh;
    overflow-y: auto;
    background: #fcfbf8;
    color: #0f172a;
    border-radius: 18px;
    padding: 16px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 24px 54px rgba(0, 0, 0, 0.45);
    font-family: inherit;
  }
  .spark-shop-cats {
    display: flex;
    gap: 6px;
    overflow-x: auto;
    padding-bottom: 8px;
    margin-bottom: 10px;
  }
  .spark-shop-cats button {
    padding: 6px 11px;
    border-radius: 999px;
    border: 1px solid #cbd5e1;
    background: #ffffff;
    color: #0f172a;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
    cursor: pointer;
  }
  .spark-shop-cats button.active {
    background: #0f172a;
    color: #ffffff;
    border-color: #0f172a;
  }
  .spark-shop-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 9px;
  }
  .spark-shop-item {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 13px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 7px;
  }
  .spark-shop-item.equipped {
    border-color: #16a34a;
    background: #f0fdf4;
  }
  .spark-shop-swatch {
    height: 24px;
    border-radius: 8px;
    border: 1px solid rgba(0,0,0,0.08);
  }
  .spark-shop-buy-btn {
    width: 100%;
    padding: 7px 8px;
    border-radius: 9px;
    border: none;
    font-size: 11.5px;
    font-weight: 700;
    cursor: pointer;
    background: #0f172a;
    color: #ffffff;
  }
  .spark-shop-buy-btn.confirm-step {
    background: #b45309;
    color: #ffffff;
  }
  .spark-shop-buy-btn.unlocked {
    background: #e2e8f0;
    color: #0f172a;
  }
  .spark-shop-buy-btn.equipped {
    background: #16a34a;
    color: #ffffff;
  }
</style>

<div id="sparkShopModalBg" aria-hidden="true">
  <div id="sparkShopCard">
    <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:1px solid #e5e7eb;margin-bottom:10px;">
      <div>
        <div style="font-size:16px;font-weight:800;color:#0f172a;">Coin Shop (55 Items)</div>
        <div id="sparkShopCoinBalance" style="font-size:12px;font-weight:700;color:#b45309;">Available Coins: 10</div>
      </div>
      <button id="sparkShopCloseBtn" type="button" style="padding:6px 10px;border-radius:9px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-weight:800;cursor:pointer;">✕</button>
    </div>

    <div class="spark-shop-cats" id="sparkShopCats">
      <button type="button" data-cat="All" class="active">All (55)</button>
      <button type="button" data-cat="Themes">Themes (15)</button>
      <button type="button" data-cat="Styles">Card Styles (12)</button>
      <button type="button" data-cat="Badges">Badges (12)</button>
      <button type="button" data-cat="Boosts">Quiz Boosts (10)</button>
      <button type="button" data-cat="Accents">Accents (6)</button>
    </div>

    <div id="sparkShopGrid" class="spark-shop-grid"></div>
    <div id="sparkShopNote" style="font-size:12px;font-weight:700;color:#15803d;margin-top:8px;min-height:16px;"></div>
  </div>
</div>

<script>
(function(){
  var SHOP_STATE_KEY = "spark_em_coin_shop_v2";
  var OLD_SHOP_KEY = "spark_em_coin_shop_v1";

  var BASE_ITEMS = [
    // 15 Themes
    ["th_cream", "Themes", "Classic Cream", 0, "#f6f3ee", "Warm study look"],
    ["th_dark", "Themes", "Midnight Slate", 25, "#0f172a", "Deep night mode"],
    ["th_emerald", "Themes", "Emerald Lab", 30, "#065f46", "Lab workbench green"],
    ["th_cobalt", "Themes", "Cobalt Circuit", 35, "#1d4ed8", "Circuit blue tone"],
    ["th_amber", "Themes", "Amber Desk", 40, "#b45309", "Warm amber study"],
    ["th_rose", "Themes", "Rose Quartz", 45, "#be123c", "Soft crimson look"],
    ["th_forest", "Themes", "Forest Study", 50, "#14532d", "Calm forest green"],
    ["th_ocean", "Themes", "Ocean Breeze", 55, "#0369a1", "Cool ocean blue"],
    ["th_sand", "Themes", "Warm Sand", 60, "#a16207", "Low-glare beige"],
    ["th_graphite", "Themes", "Graphite Grid", 65, "#334155", "Charcoal surface"],
    ["th_sunset", "Themes", "Sunset Gold", 75, "#c2410c", "Warm orange tone"],
    ["th_mint", "Themes", "Mint Fresh", 80, "#0f766e", "Crisp teal theme"],
    ["th_indigo", "Themes", "Royal Indigo", 90, "#3730a3", "Deep indigo theme"],
    ["th_carbon", "Themes", "Carbon Mono", 110, "#18181b", "Monochrome dark"],
    ["th_platinum", "Themes", "Platinum Lab", 140, "#475569", "Pro slate finish"],

    // 12 Card Styles
    ["st_crisp", "Styles", "Crisp Border", 25, "#cbd5e1", "Clean thin border"],
    ["st_shadow", "Styles", "Soft Elevation", 30, "#94a3b8", "Subtle card depth"],
    ["st_pill", "Styles", "Rounded Pill", 35, "#64748b", "Smooth rounded UI"],
    ["st_flat", "Styles", "Flat Minimal", 40, "#e2e8f0", "Minimal flat cards"],
    ["st_double", "Styles", "Double Frame", 45, "#3b82f6", "Framed card border"],
    ["st_paper", "Styles", "Notebook Card", 50, "#eab308", "Ruled paper feel"],
    ["st_bold", "Styles", "Bold Accent", 55, "#ef4444", "Strong left stripe"],
    ["st_compact", "Styles", "Compact Pro", 60, "#10b981", "Tight neat spacing"],
    ["st_contrast", "Styles", "High Contrast", 70, "#020617", "Sharp text clarity"],
    ["st_circuit", "Styles", "Circuit Trace", 85, "#0ea5e9", "PCB trace style"],
    ["st_glass", "Styles", "Frosted Tint", 95, "#6366f1", "Soft tinted surface"],
    ["st_goldrim", "Styles", "Gold Rim", 125, "#d97706", "Golden card rim"],

    // 12 Badges
    ["bg_rookie", "Badges", "Circuit Rookie", 25, "#38bdf8", "Starter lab badge"],
    ["bg_solder", "Badges", "Solder Pro", 35, "#f97316", "Joint specialist"],
    ["bg_meter", "Badges", "Multimeter Ace", 40, "#eab308", "Voltage & ohms ace"],
    ["bg_pcb", "Badges", "PCB Designer", 50, "#22c55e", "Board layout badge"],
    ["bg_volt", "Badges", "Volt Master", 55, "#2563eb", "Power precision"],
    ["bg_scope", "Badges", "Scope Expert", 65, "#8b5cf6", "Waveform pro badge"],
    ["bg_repair", "Badges", "Repair Tech", 70, "#ec4899", "Fault finder badge"],
    ["bg_logic", "Badges", "Logic Guru", 80, "#14b8a6", "Digital logic badge"],
    ["bg_power", "Badges", "Power Specialist", 95, "#dc2626", "UPS & Solar badge"],
    ["bg_scholar", "Badges", "Top Scholar", 110, "#4f46e5", "Theory topper badge"],
    ["bg_owl", "Badges", "Night Owl", 130, "#1e293b", "Late study badge"],
    ["bg_speed", "Badges", "Speed Solver", 160, "#ca8a04", "60s Blitz badge"],

    // 10 Quiz Boosts
    ["bs_time5", "Boosts", "+5s Extra Timer", 30, "#0284c7", "Extra 5s per mock"],
    ["bs_5050", "Boosts", "50-50 Hint Token", 40, "#7c3aed", "Remove 2 choices"],
    ["bs_2xp", "Boosts", "Double XP Card", 50, "#16a34a", "2x XP next quiz"],
    ["bs_shield", "Boosts", "Streak Shield", 55, "#ea580c", "Protect daily streak"],
    ["bs_mistake", "Boosts", "Mistake Saver", 45, "#db2777", "Save wrong Qs"],
    ["bs_blitz", "Boosts", "Blitz Turbo", 65, "#dc2626", "Fast blitz flow"],
    ["bs_focus", "Boosts", "Focus Audio", 40, "#0d9488", "Soft click sound"],
    ["bs_calm", "Boosts", "Calm Chime", 45, "#2563eb", "Gentle right tone"],
    ["bs_beep", "Boosts", "Lab Meter Beep", 60, "#ca8a04", "Continuity beep"],
    ["bs_bell", "Boosts", "Exam Bell Alert", 75, "#475569", "Final 10s bell"],

    // 6 Accents
    ["ac_blue", "Accents", "Blue Spark", 25, "#2563eb", "Electric blue"],
    ["ac_gold", "Accents", "Gold Arc", 40, "#d97706", "Warm gold"],
    ["ac_crimson", "Accents", "Crimson Pulse", 50, "#dc2626", "Bold crimson"],
    ["ac_teal", "Accents", "Teal Wave", 55, "#0d9488", "Fresh teal"],
    ["ac_violet", "Accents", "Violet Beam", 70, "#7c3aed", "Vibrant violet"],
    ["ac_lime", "Accents", "Lime Volt", 90, "#65a30d", "Bright volt green"]
  ];

  var SHOP_ITEMS = BASE_ITEMS.map(function(row){
    return {
      id: row[0],
      cat: row[1],
      name: row[2],
      price: row[3],
      color: row[4],
      desc: row[5]
    };
  });

  var activeCat = "All";
  var pendingConfirmId = null;

  function detectInitialCoins(){
    var keys = ["spark_coins", "coins", "sparkEmCoins", "userCoins"];
    for(var i = 0; i < keys.length; i++){
      var raw = localStorage.getItem(keys[i]);
      if(raw !== null && raw !== "" && !isNaN(Number(raw))){
        return Math.max(0, Math.floor(Number(raw)));
      }
    }
    var txt = (document.body && document.body.innerText) ? document.body.innerText : "";
    var m = txt.match(/(\d+)\s*coins/i);
    if(m && !isNaN(Number(m[1]))) return Math.max(0, Math.floor(Number(m[1])));
    return 10;
  }

  function loadShopState(){
    try {
      var raw = localStorage.getItem(SHOP_STATE_KEY);
      if(raw){
        var parsed = JSON.parse(raw);
        if(parsed && typeof parsed === "object"){
          parsed.coins = Math.max(0, Math.floor(Number(parsed.coins || 0)));
          parsed.unlocked = Array.isArray(parsed.unlocked) ? parsed.unlocked : ["th_cream"];
          parsed.equipped = (parsed.equipped && typeof parsed.equipped === "object")
            ? parsed.equipped
            : { Themes: "th_cream", Styles: "", Badges: "", Boosts: "", Accents: "" };
          return parsed;
        }
      }
    } catch(e){}

    var fallbackCoins = detectInitialCoins();
    try {
      var oldRaw = localStorage.getItem(OLD_SHOP_KEY);
      if(oldRaw){
        var oldObj = JSON.parse(oldRaw);
        if(oldObj && typeof oldObj.coins === "number" && oldObj.coins >= 0){
          fallbackCoins = Math.floor(oldObj.coins);
        }
      }
    } catch(e){}

    return {
      coins: fallbackCoins,
      unlocked: ["th_cream"],
      equipped: { Themes: "th_cream", Styles: "", Badges: "", Boosts: "", Accents: "" }
    };
  }

  function saveShopState(st){
    st.coins = Math.max(0, Math.floor(Number(st.coins || 0)));
    try {
      localStorage.setItem(SHOP_STATE_KEY, JSON.stringify(st));
      localStorage.setItem(OLD_SHOP_KEY, JSON.stringify(st));
    } catch(e){}
  }

  function applyEquippedVisuals(st){
    var fastBtn = document.getElementById("sparkFastAttBtn");
    var accId = st.equipped && st.equipped.Accents;
    var accItem = SHOP_ITEMS.find(function(x){ return x.id === accId; });
    if(fastBtn && accItem){
      fastBtn.style.borderColor = accItem.color;
    }
  }

  function renderShopItems(){
    var st = loadShopState();
    applyEquippedVisuals(st);

    var balEl = document.getElementById("sparkShopCoinBalance");
    if(balEl) balEl.textContent = "Available Coins: " + st.coins;

    var grid = document.getElementById("sparkShopGrid");
    if(!grid) return;
    grid.innerHTML = "";

    var filtered = SHOP_ITEMS.filter(function(item){
      return activeCat === "All" || item.cat === activeCat;
    });

    filtered.forEach(function(item){
      var isUnlocked = item.price === 0 || st.unlocked.indexOf(item.id) !== -1;
      var isEquipped = Boolean(st.equipped && st.equipped[item.cat] === item.id);
      var isConfirming = pendingConfirmId === item.id;

      var card = document.createElement("div");
      card.className = "spark-shop-item" + (isEquipped ? " equipped" : "");

      var sw = document.createElement("div");
      sw.className = "spark-shop-swatch";
      sw.style.background = item.color;

      var title = document.createElement("div");
      title.style.cssText = "font-size:13px;font-weight:800;color:#0f172a;";
      title.textContent = item.name;

      var meta = document.createElement("div");
      meta.style.cssText = "font-size:11px;color:#475569;line-height:1.3;";
      meta.textContent = item.cat + " · " + item.desc;

      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "spark-shop-buy-btn";

      if(isEquipped){
        btn.classList.add("equipped");
        btn.textContent = "Equipped";
      } else if(isUnlocked){
        btn.classList.add("unlocked");
        btn.textContent = "Equip";
      } else if(isConfirming){
        btn.classList.add("confirm-step");
        btn.textContent = "Confirm (" + item.price + " Coins)";
      } else {
        btn.textContent = "Unlock (" + item.price + " Coins)";
      }

      btn.onclick = function(){
        var cur = loadShopState();
        var note = document.getElementById("sparkShopNote");
        var already = item.price === 0 || cur.unlocked.indexOf(item.id) !== -1;

        if(!already){
          if(cur.coins < item.price){
            pendingConfirmId = null;
            if(note){
              note.style.color = "#dc2626";
              note.textContent = "Need " + item.price + " coins (you have " + cur.coins + ").";
            }
            renderShopItems();
            return;
          }

          if(pendingConfirmId !== item.id){
            pendingConfirmId = item.id;
            if(note){
              note.style.color = "#b45309";
              note.textContent = "Tap Confirm again to spend " + item.price + " coins on " + item.name + ".";
            }
            renderShopItems();
            return;
          }

          pendingConfirmId = null;
          cur.coins = Math.max(0, cur.coins - item.price);
          if(cur.unlocked.indexOf(item.id) === -1){
            cur.unlocked.push(item.id);
          }
          cur.equipped[item.cat] = item.id;
          saveShopState(cur);
          if(note){
            note.style.color = "#15803d";
            note.textContent = "Unlocked & equipped " + item.name + "!";
          }
          renderShopItems();
          return;
        }

        // Already unlocked: toggle equip
        pendingConfirmId = null;
        if(cur.equipped[item.cat] === item.id && item.price > 0){
          cur.equipped[item.cat] = "";
          if(note){
            note.style.color = "#334155";
            note.textContent = "Unequipped " + item.name + ".";
          }
        } else {
          cur.equipped[item.cat] = item.id;
          if(note){
            note.style.color = "#15803d";
            note.textContent = item.name + " equipped!";
          }
        }
        saveShopState(cur);
        renderShopItems();
      };

      card.appendChild(sw);
      card.appendChild(title);
      card.appendChild(meta);
      card.appendChild(btn);
      grid.appendChild(card);
    });
  }

  function openCoinShopV2(){
    var bg = document.getElementById("sparkShopModalBg");
    if(!bg) return;
    pendingConfirmId = null;
    var note = document.getElementById("sparkShopNote");
    if(note) note.textContent = "";
    renderShopItems();
    bg.classList.add("open");
  }

  function bindShopTriggersV2(){
    var btns = Array.prototype.slice.call(document.querySelectorAll("button, a, div[role='button']"));
    for(var i = 0; i < btns.length; i++){
      var b = btns[i];
      if(!b || !b.closest) continue;
      if(b.closest("#sparkShopModalBg") || b.closest("#sparkSecretModalBg")) continue;
      var txt = (b.innerText || "").trim().toLowerCase();
      if(txt.indexOf("theme shop") !== -1 || txt.indexOf("coin shop") !== -1){
        b.onclick = function(e){
          if(e && e.preventDefault) e.preventDefault();
          if(e && e.stopPropagation) e.stopPropagation();
          openCoinShopV2();
        };
      }
    }
  }

  document.addEventListener("DOMContentLoaded", function(){
    var closeBtn = document.getElementById("sparkShopCloseBtn");
    if(closeBtn){
      closeBtn.onclick = function(){
        pendingConfirmId = null;
        var bg = document.getElementById("sparkShopModalBg");
        if(bg) bg.classList.remove("open");
      };
    }

    var catBtns = document.querySelectorAll("#sparkShopCats button");
    catBtns.forEach(function(b){
      b.onclick = function(){
        pendingConfirmId = null;
        catBtns.forEach(function(x){ x.classList.remove("active"); });
        b.classList.add("active");
        activeCat = b.getAttribute("data-cat") || "All";
        renderShopItems();
      };
    });

    bindShopTriggersV2();
    applyEquippedVisuals(loadShopState());
  });

  setInterval(bindShopTriggersV2, 600);
})();
</script>
<!-- SPARK_CLEAN_SHOP_V2_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", clean_shop_block + "\n</body>", 1)
else:
    html = html + clean_shop_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Rebuild Coin Shop cleanly with 55 items, working confirm buy, and equip toggle" && git push')
print("CLEAN COIN SHOP V2 PUSHED! v=", ver)
