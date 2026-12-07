import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_LIVE_COLOUR_PAINTER_START -->.*?<!-- SPARK_LIVE_COLOUR_PAINTER_END -->', '', html, flags=re.S)

painter_block = r"""
<!-- SPARK_LIVE_COLOUR_PAINTER_START -->
<style id="sparkLiveColourPainterCss">
  :root {
    --sp-bg: #0b1120;
    --sp-surface: #111827;
    --sp-surface-2: #1e293b;
    --sp-text: #f8fafc;
    --sp-muted: #cbd5e1;
    --sp-accent: #2563eb;
    --sp-border: rgba(148, 163, 184, 0.28);
    --sp-radius: 14px;
  }

  body.spark-has-custom-theme,
  body.spark-has-custom-theme #root,
  body.spark-has-custom-theme #app,
  body.spark-has-custom-theme main {
    background: var(--sp-bg) !important;
    color: var(--sp-text) !important;
  }

  body.spark-has-custom-theme .card,
  body.spark-has-custom-theme [class*="card" i],
  body.spark-has-custom-theme [class*="panel" i],
  body.spark-has-custom-theme [class*="journey" i],
  body.spark-has-custom-theme [class*="chapter" i] {
    background: var(--sp-surface) !important;
    color: var(--sp-text) !important;
    border-color: var(--sp-border) !important;
    border-radius: var(--sp-radius) !important;
  }

  body.spark-has-custom-accent button:not(.spark-shop-btn):not(#sparkShopClose):not(#sparkAttCloseBtn),
  body.spark-has-custom-accent .btn {
    border-color: var(--sp-accent) !important;
  }

  body.spark-has-custom-accent [class*="badge" i]:not(.spark-shop-item *) {
    border-color: var(--sp-accent) !important;
  }

  #sparkEquippedHud {
    display: inline-flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
    margin-top: 8px;
  }
  .spark-eq-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 9px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 800;
    background: var(--sp-surface-2);
    color: var(--sp-text);
    border: 1px solid var(--sp-accent);
  }
</style>

<script>
(function(){
  var SHOP_KEY = "spark_em_shop_state_v4";

  var THEME_PALETTES = {
    th_cream:   { bg: "#f6f3ee", surf: "#ffffff", surf2: "#f1efe9", text: "#0f172a", muted: "#475569", dark: false },
    th_dark:    { bg: "#090d16", surf: "#111827", surf2: "#1e293b", text: "#f8fafc", muted: "#cbd5e1", dark: true },
    th_emerald: { bg: "#052e22", surf: "#064e3b", surf2: "#047857", text: "#ecfdf5", muted: "#a7f3d0", dark: true },
    th_cobalt:  { bg: "#081c46", surf: "#0f2966", surf2: "#1d4ed8", text: "#eff6ff", muted: "#bfdbfe", dark: true },
    th_amber:   { bg: "#291504", surf: "#451a03", surf2: "#78350f", text: "#fffbeb", muted: "#fde68a", dark: true },
    th_rose:    { bg: "#2b0714", surf: "#4c0519", surf2: "#881337", text: "#fff1f2", muted: "#fecdd3", dark: true },
    th_forest:  { bg: "#072614", surf: "#14532d", surf2: "#166534", text: "#f0fdf4", muted: "#bbf7d0", dark: true },
    th_ocean:   { bg: "#062338", surf: "#0c4a6e", surf2: "#0369a1", text: "#f0f9ff", muted: "#bae6fd", dark: true },
    th_sand:    { bg: "#261d09", surf: "#422006", surf2: "#713f12", text: "#fefce8", muted: "#fef08a", dark: true },
    th_graphite:{ bg: "#11161f", surf: "#1e293b", surf2: "#334155", text: "#f8fafc", muted: "#cbd5e1", dark: true },
    th_sunset:  { bg: "#2b1005", surf: "#431407", surf2: "#9a3412", text: "#fff7ed", muted: "#fed7aa", dark: true },
    th_mint:    { bg: "#062826", surf: "#134e4a", surf2: "#0f766e", text: "#f0fdfa", muted: "#99f6e4", dark: true },
    th_indigo:  { bg: "#110e36", surf: "#1e1b4b", surf2: "#3730a3", text: "#eef2ff", muted: "#c7d2fe", dark: true },
    th_carbon:  { bg: "#09090b", surf: "#18181b", surf2: "#27272a", text: "#fafafa", muted: "#d4d4d8", dark: true },
    th_platinum:{ bg: "#161d29", surf: "#273346", surf2: "#3b4b63", text: "#f8fafc", muted: "#e2e8f0", dark: true }
  };

  var ACCENT_COLORS = {
    ac_blue: "#2563eb",
    ac_gold: "#eab308",
    ac_crimson: "#ef4444",
    ac_teal: "#14b8a6",
    ac_violet: "#8b5cf6",
    ac_lime: "#84cc16"
  };

  var STYLE_RADIUS = {
    st_crisp: "8px",
    st_shadow: "14px",
    st_pill: "22px",
    st_flat: "6px",
    st_double: "12px",
    st_paper: "10px",
    st_bold: "12px",
    st_compact: "8px",
    st_contrast: "10px",
    st_circuit: "12px",
    st_glass: "18px",
    st_goldrim: "16px"
  };

  function readShop(){
    try { return JSON.parse(localStorage.getItem(SHOP_KEY) || "null") || {}; }
    catch(e){ return {}; }
  }

  function paintAppWithEquipped(){
    if(!document.body) return;
    var st = readShop();
    var eq = (st && st.equipped) ? st.equipped : {};
    var root = document.documentElement;

    var thKey = eq.Themes || "th_cream";
    var pal = THEME_PALETTES[thKey] || THEME_PALETTES.th_cream;
    var accColor = ACCENT_COLORS[eq.Accents] || pal.surf2 || "#2563eb";
    var rad = STYLE_RADIUS[eq.Styles] || "14px";

    root.style.setProperty("--sp-bg", pal.bg);
    root.style.setProperty("--sp-surface", pal.surf);
    root.style.setProperty("--sp-surface-2", pal.surf2);
    root.style.setProperty("--sp-text", pal.text);
    root.style.setProperty("--sp-muted", pal.muted);
    root.style.setProperty("--sp-accent", accColor);
    root.style.setProperty("--sp-radius", rad);

    var hasCustom = Boolean((eq.Themes && eq.Themes !== "th_cream") || eq.Accents || eq.Styles);
    if(hasCustom){
      document.body.classList.add("spark-has-custom-theme");
      document.body.style.setProperty("background", pal.bg, "important");
      document.body.style.setProperty("background-color", pal.bg, "important");
      document.body.style.setProperty("color", pal.text, "important");
    } else {
      document.body.classList.remove("spark-has-custom-theme");
      document.body.style.removeProperty("background");
      document.body.style.removeProperty("background-color");
      document.body.style.removeProperty("color");
    }

    if(eq.Accents){
      document.body.classList.add("spark-has-custom-accent");
    } else {
      document.body.classList.remove("spark-has-custom-accent");
    }

    // Paint major cards/panels when custom theme is equipped so inline/gradient cards visibly shift
    var panels = document.querySelectorAll("section, article, [class*='card' i], [class*='box' i]");
    for(var i = 0; i < panels.length; i++){
      var p = panels[i];
      if(!p || !p.closest) continue;
      if(p.closest("#sparkShopModalBg") || p.closest("#sparkSecretModalBg") || p.id === "sparkShopCard" || p.id === "sparkSecretCard") continue;
      if(hasCustom){
        p.style.setProperty("border-color", accColor, "important");
        p.style.setProperty("border-radius", rad, "important");
      } else {
        p.style.removeProperty("border-color");
        p.style.removeProperty("border-radius");
      }
    }

    // Show equipped badges/boosts strip under top profile bar
    var lb = document.getElementById("sparkFastAttBtn");
    var host = (lb && lb.parentNode && lb.parentNode.parentNode) ? lb.parentNode.parentNode : null;
    var hud = document.getElementById("sparkEquippedHud");
    var chips = [];
    if(eq.Themes && eq.Themes !== "th_cream") chips.push("Theme: " + eq.Themes.replace(/^th_/, ""));
    if(eq.Styles) chips.push("Style: " + eq.Styles.replace(/^st_/, ""));
    if(eq.Badges) chips.push("Badge: " + eq.Badges.replace(/^bg_/, ""));
    if(eq.Boosts) chips.push("Boost: " + eq.Boosts.replace(/^bs_/, ""));
    if(eq.Accents) chips.push("Accent: " + eq.Accents.replace(/^ac_/, ""));

    if(chips.length && host){
      if(!hud){
        hud = document.createElement("div");
        hud.id = "sparkEquippedHud";
        host.appendChild(hud);
      }
      hud.innerHTML = chips.map(function(c){
        return '<span class="spark-eq-chip">' + c + '</span>';
      }).join("");
    } else if(hud && hud.parentNode){
      hud.parentNode.removeChild(hud);
    }
  }

  window.__sparkPaintEquippedShop = paintAppWithEquipped;

  document.addEventListener("click", function(){
    setTimeout(paintAppWithEquipped, 60);
  }, true);

  paintAppWithEquipped();
  setInterval(paintAppWithEquipped, 900);
})();
</script>
<!-- SPARK_LIVE_COLOUR_PAINTER_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", painter_block + "\n</body>", 1)
else:
    html = html + painter_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Apply live theme colours, accents, card styles, and equipped chips across app when bought or equipped" && git push')
print("LIVE COLOUR & SHOP EFFECTS PUSHED! v=", ver)
