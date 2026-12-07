import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_REAL_COIN_DIRECT_START -->.*?<!-- SPARK_REAL_COIN_DIRECT_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_SPEND_FEATURE_ENGINE_START -->.*?<!-- SPARK_SPEND_FEATURE_ENGINE_END -->', '', html, flags=re.S)

spend_feature_block = r"""
<!-- SPARK_SPEND_FEATURE_ENGINE_START -->
<style id="sparkEquippedEffectsCss">
  body.spark-theme-dark {
    background: #0b1120 !important;
    color: #f8fafc !important;
  }
  body.spark-theme-emerald {
    background: #062e24 !important;
    color: #ecfdf5 !important;
  }
  body.spark-theme-cobalt {
    background: #0f2454 !important;
    color: #eff6ff !important;
  }
  body.spark-theme-amber {
    background: #2b1806 !important;
    color: #fffbeb !important;
  }
  body.spark-theme-rose {
    background: #2d0916 !important;
    color: #fff1f2 !important;
  }
  body.spark-style-pill button,
  body.spark-style-pill .card,
  body.spark-style-pill [class*="card" i] {
    border-radius: 18px !important;
  }
  body.spark-style-bold [class*="card" i],
  body.spark-style-bold .card {
    border-left: 5px solid var(--spark-accent-color, #2563eb) !important;
  }
</style>

<script>
(function(){
  var SHOP_KEY = "spark_em_shop_state_v4";
  var SPENT_KEY = "spark_em_spent_coins_v1";
  var BASE_EARNED_KEY = "spark_em_base_earned_coins_v1";

  function readJson(k, fb){
    try { return JSON.parse(localStorage.getItem(k) || JSON.stringify(fb)); }
    catch(e){ return fb; }
  }
  function writeJson(k, v){
    try { localStorage.setItem(k, JSON.stringify(v)); }
    catch(e){}
  }

  function scanRawAppCoins(){
    var maxFound = 0;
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
        if(v > maxFound) maxFound = v;
      }
    }

    try {
      for(var k = 0; k < localStorage.length; k++){
        var key = localStorage.key(k);
        if(!key || key === SHOP_KEY || key === SPENT_KEY || key === BASE_EARNED_KEY || key === "spark_em_master_coins_v1") continue;
        var raw = localStorage.getItem(key);
        if(!raw) continue;
        if(/coin/i.test(key) && !isNaN(Number(raw))){
          var nv = parseInt(raw, 10);
          if(nv > maxFound) maxFound = nv;
        } else if(raw.charAt(0) === "{"){
          var obj = JSON.parse(raw);
          if(obj && typeof obj === "object"){
            if(typeof obj.coins === "number" && obj.coins > maxFound) maxFound = Math.floor(obj.coins);
            if(obj.stats && typeof obj.stats.coins === "number" && obj.stats.coins > maxFound) maxFound = Math.floor(obj.stats.coins);
          }
        }
      }
    } catch(e){}

    return Math.max(0, maxFound);
  }

  function getEffectiveCoins(){
    var spent = Math.max(0, parseInt(localStorage.getItem(SPENT_KEY) || "0", 10) || 0);
    var savedBase = Math.max(0, parseInt(localStorage.getItem(BASE_EARNED_KEY) || "0", 10) || 0);
    var rawApp = scanRawAppCoins();

    // If user earned more coins in app than recorded base, update base earned
    if(rawApp > savedBase){
      savedBase = rawApp;
      try { localStorage.setItem(BASE_EARNED_KEY, String(savedBase)); } catch(e){}
    }

    var available = Math.max(0, savedBase - spent);
    return available;
  }

  function spendCoinsNow(cost){
    var amount = Math.max(0, parseInt(cost || 0, 10) || 0);
    var avail = getEffectiveCoins();
    if(avail < amount) return { ok: false, coins: avail };

    var spent = Math.max(0, parseInt(localStorage.getItem(SPENT_KEY) || "0", 10) || 0);
    var nextSpent = spent + amount;
    var nextAvail = Math.max(0, avail - amount);

    try { localStorage.setItem(SPENT_KEY, String(nextSpent)); } catch(e){}

    var st = readJson(SHOP_KEY, { coins: nextAvail, unlocked: ["th_cream"], equipped: { Themes: "th_cream" } });
    st.coins = nextAvail;
    writeJson(SHOP_KEY, st);

    // Reflect spent balance on visible "<n> coins" badge in app
    var nodes = document.querySelectorAll("span, div, p, strong, b");
    for(var i = 0; i < nodes.length; i++){
      var el = nodes[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      if(/^\d+\s*coins?$/i.test((el.textContent || "").trim())){
        el.textContent = el.textContent.replace(/^\d+/, String(nextAvail));
      }
    }

    return { ok: true, coins: nextAvail };
  }

  function applyEquippedFeaturesToApp(st){
    if(!document.body || !st || !st.equipped) return;
    var eq = st.equipped;

    document.body.classList.remove(
      "spark-theme-dark",
      "spark-theme-emerald",
      "spark-theme-cobalt",
      "spark-theme-amber",
      "spark-theme-rose",
      "spark-style-pill",
      "spark-style-bold"
    );

    if(eq.Themes === "th_dark" || eq.Themes === "th_carbon") document.body.classList.add("spark-theme-dark");
    else if(eq.Themes === "th_emerald" || eq.Themes === "th_forest" || eq.Themes === "th_mint") document.body.classList.add("spark-theme-emerald");
    else if(eq.Themes === "th_cobalt" || eq.Themes === "th_ocean" || eq.Themes === "th_indigo") document.body.classList.add("spark-theme-cobalt");
    else if(eq.Themes === "th_amber" || eq.Themes === "th_sand" || eq.Themes === "th_sunset") document.body.classList.add("spark-theme-amber");
    else if(eq.Themes === "th_rose") document.body.classList.add("spark-theme-rose");

    if(eq.Styles === "st_pill") document.body.classList.add("spark-style-pill");
    if(eq.Styles === "st_bold") document.body.classList.add("spark-style-bold");

    var accentMap = {
      ac_blue: "#2563eb",
      ac_gold: "#d97706",
      ac_crimson: "#dc2626",
      ac_teal: "#0d9488",
      ac_violet: "#7c3aed",
      ac_lime: "#65a30d"
    };
    var accColor = accentMap[eq.Accents] || "#1e293b";
    document.body.style.setProperty("--spark-accent-color", accColor);

    var fastBtn = document.getElementById("sparkFastAttBtn");
    if(fastBtn){
      fastBtn.style.borderColor = accColor;
    }
  }

  // Expose clean helpers for Shop UI
  window.__sparkGetCoinsV5 = getEffectiveCoins;
  window.__sparkSpendCoinsV5 = spendCoinsNow;
  window.__sparkApplyShopEffectsV5 = applyEquippedFeaturesToApp;

  function syncShopView(){
    var coins = getEffectiveCoins();
    var st = readJson(SHOP_KEY, { coins: coins, unlocked: ["th_cream"], equipped: { Themes: "th_cream" } });
    st.coins = coins;
    writeJson(SHOP_KEY, st);
    applyEquippedFeaturesToApp(st);

    var bal = document.getElementById("sparkShopBalText");
    if(bal) bal.textContent = "Available Coins: " + coins;
  }

  syncShopView();
  setTimeout(syncShopView, 200);
  setInterval(syncShopView, 800);
})();
</script>
<!-- SPARK_SPEND_FEATURE_ENGINE_END -->
"""

# Wire V4 buy handler directly to __sparkGetCoinsV5, __sparkSpendCoinsV5, and __sparkApplyShopEffectsV5
html = html.replace(
    "var cur = getShopState();",
    "var cur = getShopState(); cur.coins = (window.__sparkGetCoinsV5 ? window.__sparkGetCoinsV5() : cur.coins);"
)
html = html.replace(
    "cur.coins = nextCoins;\n          writeJson(SHOP_KEY, cur);\n          setVaultCoins(nextCoins);",
    "var res = window.__sparkSpendCoinsV5 ? window.__sparkSpendCoinsV5(item.price) : { ok: true, coins: Math.max(0, cur.coins - item.price) };\n          if(!res.ok) return;\n          cur.coins = res.coins;\n          writeJson(SHOP_KEY, cur);\n          if(window.__sparkApplyShopEffectsV5) window.__sparkApplyShopEffectsV5(cur);"
)
html = html.replace(
    "writeJson(SHOP_KEY, cur);",
    "writeJson(SHOP_KEY, cur); if(window.__sparkApplyShopEffectsV5) window.__sparkApplyShopEffectsV5(cur);"
)

if "</body>" in html:
    html = html.replace("</body>", spend_feature_block + "\n</body>", 1)
else:
    html = html + spend_feature_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Enable real coin deduction on shop purchase and live theme/style/accent application" && git push')
print("COIN SPEND & FEATURE APPLY PUSHED! v=", ver)
