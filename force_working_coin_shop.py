import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

# Clean previous coin shop blocks to prevent handler conflicts
html = re.sub(r'<!-- SPARK_CLEAN_SHOP_V2_START -->.*?<!-- SPARK_CLEAN_SHOP_V2_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_SHOP_BUY_FINAL_START -->.*?<!-- SPARK_SHOP_BUY_FINAL_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_FORCE_SHOP_V3_START -->.*?<!-- SPARK_FORCE_SHOP_V3_END -->', '', html, flags=re.S)

force_shop_block = r"""
<!-- SPARK_FORCE_SHOP_V3_START -->
<style id="sparkForceShopV3Css">
  #sparkShopModalBg {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 99999;
    background: rgba(15, 23, 42, 0.85);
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
    box-shadow: 0 24px 54px rgba(0, 0, 0, 0.48);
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
    padding: 8px;
    border-radius: 9px;
    border: none;
    font-size: 12px;
    font-weight: 800;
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
        <div id="sparkShopCoinBalance" style="font-size:12.5px;font-weight:800;color:#b45309;">Available Coins: 0</div>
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
    <div id="sparkShopNote" style="font-size:12px;font-weight:700;color:#15803d;margin-top:8px;min-height:18px;"></div>
  </div>
</div>

<script>
(function(){
  var STORAGE_KEY = "spark_em_shop_v3";
  var activeCat = "All";

  var ITEMS = [
    // 15 Themes
    ["th_cream","Themes","Classic Cream",0,"#f6f3ee","Warm study look"],
    ["th_dark","Themes","Midnight Slate",15,"#0f172a","Deep night mode"],
    ["th_emerald","Themes","Emerald Lab",20,"#065f46","Lab green"],
    ["th_cobalt","Themes","Cobalt Circuit",25,"#1d4ed8","Circuit blue"],
    ["th_amber","Themes","Amber Desk",25,"#b45309","Warm amber"],
    ["th_rose","Themes","Rose Quartz",30,"#be123c","Crimson look"],
    ["th_forest","Themes","Forest Study",35,"#14532d","Forest green"],
    ["th_ocean","Themes","Ocean Breeze",35,"#0369a1","Ocean blue"],
    ["th_sand","Themes","Warm Sand",40,"#a16207","Desert beige"],
    ["th_graphite","Themes","Graphite Grid",45,"#334155","Charcoal grid"],
    ["th_sunset","Themes","Sunset Gold",50,"#c2410c","Warm orange"],
    ["th_mint","Themes","Mint Fresh",55,"#0f766e","Teal theme"],
    ["th_indigo","Themes","Royal Indigo",60,"#3730a3","Indigo theme"],
    ["th_carbon","Themes","Carbon Mono",70,"#18181b","Monochrome dark"],
    ["th_platinum","Themes","Platinum Lab",85,"#475569","Pro slate"],

    // 12 Card Styles
    ["st_crisp","Styles","Crisp Border",15,"#cbd5e1","Thin border"],
    ["st_shadow","Styles","Soft Elevation",20,"#94a3b8","Card depth"],
    ["st_pill","Styles","Rounded Pill",20,"#64748b","Smooth corners"],
    ["st_flat","Styles","Flat Minimal",25,"#e2e8f0","Flat cards"],
    ["st_double","Styles","Double Frame",30,"#3b82f6","Framed border"],
    ["st_paper","Styles","Notebook Card",30,"#eab308","Ruled feel"],
    ["st_bold","Styles","Bold Accent",35,"#ef4444","Strong stripe"],
    ["st_compact","Styles","Compact Pro",40,"#10b981","Tight spacing"],
    ["st_contrast","Styles","High Contrast",45,"#020617","Sharp contrast"],
    ["st_circuit","Styles","Circuit Trace",50,"#0ea5e9","PCB style"],
    ["st_glass","Styles","Frosted Tint",60,"#6366f1","Soft tint"],
    ["st_goldrim","Styles","Gold Rim",75,"#d97706","Golden rim"],

    // 12 Badges
    ["bg_rookie","Badges","Circuit Rookie",15,"#38bdf8","Starter badge"],
    ["bg_solder","Badges","Solder Pro",20,"#f97316","Joint pro"],
    ["bg_meter","Badges","Multimeter Ace",25,"#eab308","Meter ace"],
    ["bg_pcb","Badges","PCB Designer",30,"#22c55e","Board badge"],
    ["bg_volt","Badges","Volt Master",35,"#2563eb","Volt badge"],
    ["bg_scope","Badges","Scope Expert",40,"#8b5cf6","Scope badge"],
    ["bg_repair","Badges","Repair Tech",45,"#ec4899","Repair badge"],
    ["bg_logic","Badges","Logic Guru",50,"#14b8a6","Logic badge"],
    ["bg_power","Badges","Power Specialist",60,"#dc2626","Power badge"],
    ["bg_scholar","Badges","Top Scholar",70,"#4f46e5","Scholar badge"],
    ["bg_owl","Badges","Night Owl",80,"#1e293b","Night badge"],
    ["bg_speed","Badges","Speed Solver",95,"#ca8a04","Blitz badge"],

    // 10 Quiz Boosts
    ["bs_time5","Boosts","+5s Extra Timer",20,"#0284c7","+5s mock"],
    ["bs_5050","Boosts","50-50 Hint Token",25,"#7c3aed","50-50 hint"],
    ["bs_2xp","Boosts","Double XP Card",30,"#16a34a","2x XP"],
    ["bs_shield","Boosts","Streak Shield",35,"#ea580c","Streak safe"],
    ["bs_mistake","Boosts","Mistake Saver",30,"#db2777","Save mistakes"],
    ["bs_blitz","Boosts","Blitz Turbo",45,"#dc2626","Blitz speed"],
    ["bs_focus","Boosts","Focus Audio",25,"#0d9488","Soft click"],
    ["bs_calm","Boosts","Calm Chime",30,"#2563eb","Calm tone"],
    ["bs_beep","Boosts","Lab Meter Beep",40,"#ca8a04","Tester beep"],
    ["bs_bell","Boosts","Exam Bell Alert",50,"#475569","10s bell"],

    // 6 Accents
    ["ac_blue","Accents","Blue Spark",15,"#2563eb","Blue accent"],
    ["ac_gold","Accents","Gold Arc",25,"#d97706","Gold accent"],
    ["ac_crimson","Accents","Crimson Pulse",30,"#dc2626","Red accent"],
    ["ac_teal","Accents","Teal Wave",35,"#0d9488","Teal accent"],
    ["ac_violet","Accents","Violet Beam",45,"#7c3aed","Violet accent"],
    ["ac_lime","Accents","Lime Volt",60,"#65a30d","Lime accent"]
  ].map(function(r){
    return { id: r[0], cat: r[1], name: r[2], price: r[3], color: r[4], desc: r[5] };
  });

  function findCoinTextElement(){
    var els = Array.prototype.slice.call(document.querySelectorAll("span, div, p, strong, b"));
    for(var i = 0; i < els.length; i++){
      var el = els[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      var txt = (el.textContent || "").trim();
      if(/^\d+\s*coins$/i.test(txt)) return el;
    }
    return null;
  }

  function readCoinsFromPage(){
    var el = findCoinTextElement();
    if(el){
      var m = (el.textContent || "").trim().match(/^(\d+)\s*coins$/i);
      if(m) return Math.max(0, parseInt(m[1], 10));
    }
    var keys = ["spark_coins", "coins", "sparkEmCoins", "userCoins"];
    for(var k = 0; k < keys.length; k++){
      var v = localStorage.getItem(keys[k]);
      if(v !== null && v !== "" && !isNaN(Number(v))) return Math.max(0, parseInt(v, 10));
    }
    return 0;
  }

  function writeCoinsToPage(c){
    var safe = Math.max(0, parseInt(c || 0, 10));
    var el = findCoinTextElement();
    if(el){
      el.textContent = el.textContent.replace(/^\d+/, String(safe));
    }
    try { localStorage.setItem("spark_coins", String(safe)); } catch(e){}
  }

  function loadState(){
    var pageCoins = readCoinsFromPage();
    var st = null;
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if(raw) st = JSON.parse(raw);
    } catch(e){}

    if(!st || typeof st !== "object"){
      st = {
        coins: pageCoins,
        unlocked: ["th_cream"],
        equipped: { Themes: "th_cream", Styles: "", Badges: "", Boosts: "", Accents: "" }
      };
    }

    st.unlocked = Array.isArray(st.unlocked) ? st.unlocked : ["th_cream"];
    st.equipped = (st.equipped && typeof st.equipped === "object")
      ? st.equipped
      : { Themes: "th_cream", Styles: "", Badges: "", Boosts: "", Accents: "" };

    // Always pull live coins if app has more coins than shop state
    if(pageCoins > Number(st.coins || 0)){
      st.coins = pageCoins;
    }
    st.coins = Math.max(0, parseInt(st.coins || 0, 10));
    return st;
  }

  function saveState(st){
    st.coins = Math.max(0, parseInt(st.coins || 0, 10));
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(st)); } catch(e){}
    writeCoinsToPage(st.coins);
  }

  function renderShop(){
    var st = loadState();
    saveState(st);

    var bal = document.getElementById("sparkShopCoinBalance");
    if(bal) bal.textContent = "Available Coins: " + st.coins;

    var grid = document.getElementById("sparkShopGrid");
    if(!grid) return;
    grid.innerHTML = "";

    var list = ITEMS.filter(function(it){
      return activeCat === "All" || it.cat === activeCat;
    });

    list.forEach(function(item){
      var unlocked = item.price === 0 || st.unlocked.indexOf(item.id) !== -1;
      var equipped = Boolean(st.equipped && st.equipped[item.cat] === item.id);

      var card = document.createElement("div");
      card.className = "spark-shop-item" + (equipped ? " equipped" : "");

      var sw = document.createElement("div");
      sw.className = "spark-shop-swatch";
      sw.style.background = item.color;

      var nm = document.createElement("div");
      nm.style.cssText = "font-size:13px;font-weight:800;color:#0f172a;";
      nm.textContent = item.name;

      var ds = document.createElement("div");
      ds.style.cssText = "font-size:11px;color:#475569;";
      ds.textContent = item.cat + " · " + item.desc;

      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "spark-shop-buy-btn" + (equipped ? " equipped" : (unlocked ? " unlocked" : ""));
      btn.textContent = equipped ? "Equipped" : (unlocked ? "Equip" : ("Buy (" + item.price + " Coins)"));

      btn.onclick = function(){
        var cur = loadState();
        var note = document.getElementById("sparkShopNote");
        var isUnl = item.price === 0 || cur.unlocked.indexOf(item.id) !== -1;

        if(!isUnl){
          if(cur.coins < item.price){
            if(note){
              note.style.color = "#dc2626";
              note.textContent = "Need " + item.price + " coins (Available: " + cur.coins + ").";
            }
            return;
          }
          cur.coins = cur.coins - item.price;
          if(cur.unlocked.indexOf(item.id) === -1) cur.unlocked.push(item.id);
          cur.equipped[item.cat] = item.id;
          saveState(cur);
          if(note){
            note.style.color = "#15803d";
            note.textContent = "Bought & equipped " + item.name + "! Left: " + cur.coins + " coins.";
          }
          renderShop();
          return;
        }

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
        saveState(cur);
        renderShop();
      };

      card.appendChild(sw);
      card.appendChild(nm);
      card.appendChild(ds);
      card.appendChild(btn);
      grid.appendChild(card);
    });
  }

  function openShopNow(){
    var bg = document.getElementById("sparkShopModalBg");
    if(!bg) return;
    var note = document.getElementById("sparkShopNote");
    if(note) note.textContent = "";
    renderShop();
    bg.classList.add("open");
  }

  window.sparkOpenCoinShop = openShopNow;

  // Capture clicks on Theme Shop / Coin Shop buttons before other listeners
  document.addEventListener("click", function(e){
    var target = e.target && e.target.closest ? e.target.closest("button, a, div[role='button']") : null;
    if(!target) return;
    if(target.closest("#sparkShopModalBg")) return;
    var t = (target.innerText || target.textContent || "").trim().toLowerCase();
    if(t.indexOf("theme shop") !== -1 || t.indexOf("coin shop") !== -1){
      e.preventDefault();
      e.stopPropagation();
      if(e.stopImmediatePropagation) e.stopImmediatePropagation();
      openShopNow();
    }
  }, true);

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
        renderShop();
      };
    });
  });
})();
</script>
<!-- SPARK_FORCE_SHOP_V3_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", force_shop_block + "\n</body>", 1)
else:
    html = html + force_shop_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Force standalone working Coin Shop with live coin sync and direct buy/equip" && git push')
print("FORCE WORKING COIN SHOP PUSHED! v=", ver)
