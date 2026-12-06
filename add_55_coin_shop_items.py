import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_COIN_SHOP_55_START -->.*?<!-- SPARK_COIN_SHOP_55_END -->', '', html, flags=re.S)

coin_shop_block = r"""
<!-- SPARK_COIN_SHOP_55_START -->
<style id="sparkCoinShop55Css">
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
    gap: 8px;
  }
  .spark-shop-item.equipped {
    border-color: #2563eb;
    background: #eff6ff;
  }
  .spark-shop-swatch {
    height: 26px;
    border-radius: 8px;
    border: 1px solid rgba(0,0,0,0.08);
  }
  .spark-shop-buy-btn {
    width: 100%;
    padding: 7px 8px;
    border-radius: 9px;
    border: none;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    background: #0f172a;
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
        <div id="sparkShopCoinBalance" style="font-size:12px;font-weight:700;color:#b45309;">Coins: 10</div>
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
    <div id="sparkShopNote" style="font-size:12px;font-weight:600;color:#15803d;margin-top:8px;min-height:16px;"></div>
  </div>
</div>

<script>
(function(){
  var SHOP_STATE_KEY = "spark_em_coin_shop_v1";

  var SHOP_ITEMS = [
    // 15 Themes
    { id: "th_cream", cat: "Themes", name: "Classic Cream", price: 0, color: "#f6f3ee", desc: "Warm study paper look" },
    { id: "th_dark", cat: "Themes", name: "Midnight Slate", price: 5, color: "#0f172a", desc: "Deep night focus mode" },
    { id: "th_emerald", cat: "Themes", name: "Emerald Lab", price: 10, color: "#065f46", desc: "Electronics workbench green" },
    { id: "th_cobalt", cat: "Themes", name: "Cobalt Circuit", price: 10, color: "#1d4ed8", desc: "Clean blue schematic tone" },
    { id: "th_amber", cat: "Themes", name: "Amber Desk", price: 15, color: "#b45309", desc: "Warm golden study contrast" },
    { id: "th_rose", cat: "Themes", name: "Rose Quartz", price: 15, color: "#be123c", desc: "Soft crimson accent palette" },
    { id: "th_forest", cat: "Themes", name: "Forest Study", price: 20, color: "#14532d", desc: "Calm dark botanical green" },
    { id: "th_ocean", cat: "Themes", name: "Ocean Breeze", price: 20, color: "#0369a1", desc: "Cool coastal blue theme" },
    { id: "th_sand", cat: "Themes", name: "Warm Sand", price: 25, color: "#a16207", desc: "Low-glare desert beige" },
    { id: "th_graphite", cat: "Themes", name: "Graphite Grid", price: 25, color: "#334155", desc: "Technical charcoal surface" },
    { id: "th_sunset", cat: "Themes", name: "Sunset Gold", price: 30, color: "#c2410c", desc: "High-energy warm orange" },
    { id: "th_mint", cat: "Themes", name: "Mint Fresh", price: 30, color: "#0f766e", desc: "Crisp teal study theme" },
    { id: "th_indigo", cat: "Themes", name: "Royal Indigo", price: 35, color: "#3730a3", desc: "Deep indigo night theme" },
    { id: "th_carbon", cat: "Themes", name: "Carbon Mono", price: 40, color: "#18181b", desc: "Pure monochrome dark" },
    { id: "th_platinum", cat: "Themes", name: "Platinum Lab", price: 50, color: "#475569", desc: "Premium metallic slate" },

    // 12 Card Styles
    { id: "st_crisp", cat: "Styles", name: "Crisp Border", price: 5, color: "#cbd5e1", desc: "Clean thin card outline" },
    { id: "st_shadow", cat: "Styles", name: "Soft Elevation", price: 10, color: "#94a3b8", desc: "Subtle depth shadow" },
    { id: "st_pill", cat: "Styles", name: "Rounded Pill", price: 10, color: "#64748b", desc: "Extra smooth corners" },
    { id: "st_flat", cat: "Styles", name: "Flat Minimal", price: 15, color: "#e2e8f0", desc: "Zero-shadow clean cards" },
    { id: "st_double", cat: "Styles", name: "Double Frame", price: 15, color: "#3b82f6", desc: "Framed technical border" },
    { id: "st_paper", cat: "Styles", name: "Notebook Card", price: 20, color: "#eab308", desc: "Classic ruled card feel" },
    { id: "st_bold", cat: "Styles", name: "Bold Accent", price: 20, color: "#ef4444", desc: "Strong left accent stripe" },
    { id: "st_compact", cat: "Styles", name: "Compact Pro", price: 25, color: "#10b981", desc: "Tight dense layout" },
    { id: "st_contrast", cat: "Styles", name: "High Contrast", price: 25, color: "#020617", desc: "Maximum text clarity" },
    { id: "st_circuit", cat: "Styles", name: "Circuit Trace", price: 30, color: "#0ea5e9", desc: "PCB border styling" },
    { id: "st_glass", cat: "Styles", name: "Frosted Tint", price: 35, color: "#6366f1", desc: "Translucent card surface" },
    { id: "st_goldrim", cat: "Styles", name: "Gold Rim", price: 45, color: "#d97706", desc: "Golden card border finish" },

    // 12 Badges
    { id: "bg_rookie", cat: "Badges", name: "Circuit Rookie", price: 5, color: "#38bdf8", desc: "Starter lab title badge" },
    { id: "bg_solder", cat: "Badges", name: "Solder Pro", price: 10, color: "#f97316", desc: "Clean joint specialist" },
    { id: "bg_meter", cat: "Badges", name: "Multimeter Ace", price: 10, color: "#eab308", desc: "Voltage & ohms master" },
    { id: "bg_pcb", cat: "Badges", name: "PCB Designer", price: 15, color: "#22c55e", desc: "Board layout pro badge" },
    { id: "bg_volt", cat: "Badges", name: "Volt Master", price: 15, color: "#2563eb", desc: "High-precision power badge" },
    { id: "bg_scope", cat: "Badges", name: "Scope Expert", price: 20, color: "#8b5cf6", desc: "Waveform analyzer title" },
    { id: "bg_repair", cat: "Badges", name: "Repair Tech", price: 20, color: "#ec4899", desc: "Hardware fault finder" },
    { id: "bg_logic", cat: "Badges", name: "Logic Guru", price: 25, color: "#14b8a6", desc: "Digital gates specialist" },
    { id: "bg_power", cat: "Badges", name: "Power Specialist", price: 30, color: "#dc2626", desc: "UPS & Solar pro title" },
    { id: "bg_scholar", cat: "Badges", name: "Top Scholar", price: 35, color: "#4f46e5", desc: "Exam theory topper badge" },
    { id: "bg_owl", cat: "Badges", name: "Night Owl", price: 40, color: "#1e293b", desc: "Late-night revision badge" },
    { id: "bg_speed", cat: "Badges", name: "Speed Solver", price: 50, color: "#ca8a04", desc: "60s Blitz champion badge" },

    // 10 Quiz Boosts
    { id: "bs_time5", cat: "Boosts", name: "+5s Extra Timer", price: 10, color: "#0284c7", desc: "Extra 5 seconds per mock" },
    { id: "bs_5050", cat: "Boosts", name: "50-50 Hint Token", price: 15, color: "#7c3aed", desc: "Eliminate 2 wrong choices" },
    { id: "bs_2xp", cat: "Boosts", name: "Double XP Card", price: 20, color: "#16a34a", desc: "2x XP on next chapter quiz" },
    { id: "bs_shield", cat: "Boosts", name: "Streak Shield", price: 20, color: "#ea580c", desc: "Protect daily study streak" },
    { id: "bs_mistake", cat: "Boosts", name: "Mistake Saver", price: 15, color: "#db2777", desc: "Auto-bookmark wrong Qs" },
    { id: "bs_blitz", cat: "Boosts", name: "Blitz Turbo", price: 25, color: "#dc2626", desc: "Fast transition in 60s Blitz" },
    { id: "bs_focus", cat: "Boosts", name: "Focus Audio Pack", price: 15, color: "#0d9488", desc: "Soft study click feedback" },
    { id: "bs_calm", cat: "Boosts", name: "Calm Chime Pack", price: 15, color: "#2563eb", desc: "Gentle correct answer tone" },
    { id: "bs_beep", cat: "Boosts", name: "Lab Meter Beep", price: 20, color: "#ca8a04", desc: "Continuity tester sound" },
    { id: "bs_bell", cat: "Boosts", name: "Exam Bell Alert", price: 25, color: "#475569", desc: "Final 10s warning bell" },

    // 6 Accents
    { id: "ac_blue", cat: "Accents", name: "Blue Spark", price: 5, color: "#2563eb", desc: "Electric blue buttons" },
    { id: "ac_gold", cat: "Accents", name: "Gold Arc", price: 10, color: "#d97706", desc: "Warm gold highlights" },
    { id: "ac_crimson", cat: "Accents", name: "Crimson Pulse", price: 15, color: "#dc2626", desc: "Bold red accent highlights" },
    { id: "ac_teal", cat: "Accents", name: "Teal Wave", price: 15, color: "#0d9488", desc: "Fresh teal highlights" },
    { id: "ac_violet", cat: "Accents", name: "Violet Beam", price: 20, color: "#7c3aed", desc: "Vibrant purple accents" },
    { id: "ac_lime", cat: "Accents", name: "Lime Volt", price: 25, color: "#65a30d", desc: "Bright volt green accents" }
  ];

  var activeCat = "All";

  function detectUserCoins(){
    // Check common coin keys in localStorage, fallback to 10
    var keys = ["spark_coins", "coins", "sparkEmCoins", "userCoins"];
    for(var i = 0; i < keys.length; i++){
      var v = localStorage.getItem(keys[i]);
      if(v !== null && !isNaN(Number(v))) return Number(v);
    }
    var m = (document.body ? document.body.innerText : "").match(/(\d+)\s*coins/i);
    if(m) return Number(m[1]);
    return 10;
  }

  function loadShopState(){
    try {
      var st = JSON.parse(localStorage.getItem(SHOP_STATE_KEY) || "null");
      if(st && typeof st === "object") return st;
    } catch(e){}
    return {
      coins: detectUserCoins(),
      unlocked: ["th_cream"],
      equipped: { Themes: "th_cream", Styles: "", Badges: "", Boosts: "", Accents: "" }
    };
  }

  function saveShopState(st){
    try {
      localStorage.setItem(SHOP_STATE_KEY, JSON.stringify(st));
    } catch(e){}
  }

  function renderShopItems(){
    var st = loadShopState();
    var balEl = document.getElementById("sparkShopCoinBalance");
    if(balEl) balEl.textContent = "Available Coins: " + st.coins;

    var grid = document.getElementById("sparkShopGrid");
    if(!grid) return;
    grid.innerHTML = "";

    var filtered = SHOP_ITEMS.filter(function(item){
      return activeCat === "All" || item.cat === activeCat;
    });

    filtered.forEach(function(item){
      var isUnlocked = st.unlocked.indexOf(item.id) !== -1 || item.price === 0;
      var isEquipped = st.equipped && st.equipped[item.cat] === item.id;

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
      btn.className = "spark-shop-buy-btn" + (isEquipped ? " equipped" : (isUnlocked ? " unlocked" : ""));

      if(isEquipped){
        btn.textContent = "Equipped";
      } else if(isUnlocked){
        btn.textContent = "Equip";
      } else {
        btn.textContent = "Unlock (" + item.price + " Coins)";
      }

      btn.onclick = function(){
        var cur = loadShopState();
        var note = document.getElementById("sparkShopNote");
        var already = cur.unlocked.indexOf(item.id) !== -1 || item.price === 0;

        if(!already){
          if(cur.coins < item.price){
            if(note){
              note.style.color = "#dc2626";
              note.textContent = "Not enough coins (" + item.price + " needed). Solve quizzes to earn more!";
            }
            return;
          }
          cur.coins -= item.price;
          cur.unlocked.push(item.id);
        }

        if(!cur.equipped) cur.equipped = {};
        cur.equipped[item.cat] = item.id;
        saveShopState(cur);

        if(note){
          note.style.color = "#15803d";
          note.textContent = item.name + " equipped!";
        }
        renderShopItems();
      };

      card.appendChild(sw);
      card.appendChild(title);
      card.appendChild(meta);
      card.appendChild(btn);
      grid.appendChild(card);
    });
  }

  function openCoinShop(){
    var bg = document.getElementById("sparkShopModalBg");
    if(!bg) return;
    var st = loadShopState();
    var liveCoins = detectUserCoins();
    if(liveCoins > st.coins && st.unlocked.length <= 1){
      st.coins = liveCoins;
      saveShopState(st);
    }
    var note = document.getElementById("sparkShopNote");
    if(note) note.textContent = "";
    renderShopItems();
    bg.classList.add("open");
  }

  function bindThemeShopButton(){
    var btns = Array.prototype.slice.call(document.querySelectorAll("button, a, div[role='button']"));
    for(var i = 0; i < btns.length; i++){
      var txt = (btns[i].innerText || "").trim().toLowerCase();
      if(txt.indexOf("theme shop") !== -1 || txt.indexOf("coin shop") !== -1){
        if(btns[i].dataset.sparkShop55Bound !== "1"){
          btns[i].dataset.sparkShop55Bound = "1";
          btns[i].onclick = function(e){
            if(e && e.preventDefault) e.preventDefault();
            if(e && e.stopPropagation) e.stopPropagation();
            openCoinShop();
          };
        }
      }
    }
  }

  document.addEventListener("DOMContentLoaded", function(){
    var closeBtn = document.getElementById("sparkShopCloseBtn");
    if(closeBtn){
      closeBtn.onclick = function(){
        var bg = document.getElementById("sparkShopModalBg");
        if(bg) bg.classList.remove("open");
      };
    }

    var catBtns = document.querySelectorAll("#sparkShopCats button");
    catBtns.forEach(function(b){
      b.onclick = function(){
        catBtns.forEach(function(x){ x.classList.remove("active"); });
        b.classList.add("active");
        activeCat = b.getAttribute("data-cat") || "All";
        renderShopItems();
      };
    });

    bindThemeShopButton();
  });

  setInterval(bindThemeShopButton, 600);
})();
</script>
<!-- SPARK_COIN_SHOP_55_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", coin_shop_block + "\n</body>", 1)
else:
    html = html + coin_shop_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add 55 different items across 5 categories in Coin Shop" && git push')
print("55-ITEM COIN SHOP PUSHED! v=", ver)
