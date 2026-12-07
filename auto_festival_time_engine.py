import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_FESTIVAL_EVENT_START -->.*?<!-- SPARK_FESTIVAL_EVENT_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_REAL_FEST_V2_START -->.*?<!-- SPARK_REAL_FEST_V2_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_AUTO_FEST_TIME_START -->.*?<!-- SPARK_AUTO_FEST_TIME_END -->', '', html, flags=re.S)

auto_fest_block = r"""
<!-- SPARK_AUTO_FEST_TIME_START -->
<style id="sparkAutoFestCss">
  body.spark-fest-active {
    --fest-bg: #1c0f05;
    --fest-surface: #2b1607;
    --fest-surface-2: #3d1f0a;
    --fest-accent: #f59e0b;
    --fest-gold: #fde047;
    --fest-text: #fffbeb;
    background: radial-gradient(circle at top, #3b1c07 0%, var(--fest-bg) 72%) !important;
    color: var(--fest-text) !important;
  }

  body.spark-fest-active section,
  body.spark-fest-active article,
  body.spark-fest-active [class*="card" i],
  body.spark-fest-active [class*="box" i],
  body.spark-fest-active [class*="panel" i] {
    background-color: var(--fest-surface) !important;
    border-color: rgba(245, 158, 11, 0.45) !important;
    box-shadow: 0 8px 24px rgba(245, 158, 11, 0.12) !important;
  }

  body.spark-fest-active button:not(.spark-shop-btn):not(#sparkShopClose):not(#sparkAttCloseBtn):not(#sparkEventCloseBtn) {
    border-color: rgba(253, 224, 71, 0.45) !important;
  }

  #sparkDeepaLampBar {
    display: flex;
    justify-content: space-around;
    align-items: center;
    padding: 7px 10px 3px 10px;
    font-size: 15px;
    pointer-events: none;
  }
  .spark-deepa-flame {
    display: inline-block;
    animation: sparkDeepaFlicker 1.3s ease-in-out infinite alternate;
    filter: drop-shadow(0 0 8px rgba(251, 191, 36, 0.85));
  }
  .spark-deepa-flame:nth-child(even) {
    animation-delay: 0.45s;
  }
  @keyframes sparkDeepaFlicker {
    0% { transform: scale(0.92) translateY(1px); opacity: 0.72; }
    100% { transform: scale(1.14) translateY(-1px); opacity: 1; }
  }

  #sparkFestAutoCard {
    margin: 6px 10px 8px 10px;
    padding: 12px 14px;
    border-radius: 16px;
    background: linear-gradient(130deg, #451a03 0%, #92400e 55%, #b45309 100%);
    color: #fffbeb;
    border: 1.5px solid rgba(253, 224, 71, 0.75);
    box-shadow: 0 12px 28px rgba(217, 119, 6, 0.25);
  }
  .spark-fest-auto-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .spark-fest-auto-title {
    font-size: 14px;
    font-weight: 900;
    color: #fef08a;
  }
  .spark-fest-auto-sub {
    font-size: 11.5px;
    color: #fde68a;
    margin-top: 2px;
  }
  .spark-fest-act-btn {
    padding: 6px 10px;
    border-radius: 10px;
    border: 1px solid rgba(254, 240, 138, 0.55);
    background: rgba(15, 23, 42, 0.55);
    color: #fef08a;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
    white-space: nowrap;
  }
  .spark-fest-act-btn.gold {
    background: #facc15;
    color: #0f172a;
    border-color: #fef08a;
  }
  body.spark-fest-off #sparkDeepaLampBar,
  body.spark-fest-off #sparkFestAutoCard {
    display: none !important;
  }
</style>

<script>
(function(){
  if(window.__sparkAutoFestInit) return;
  window.__sparkAutoFestInit = true;

  var FEST_ON_KEY = "spark_em_fest_decor_v1";
  var DEEP_GIFT_KEY = "spark_em_deepotsava_gift_v1";
  var EV_KEY = "spark_em_events_state_v1";
  var DEEP_EV_ID = "ev_deepotsava_8";
  var DEEP_GOAL = 8;
  var DEEP_REWARD = 35;

  function detectFestivalByDate(now){
    var m = now.getMonth() + 1; // 1..12
    var d = now.getDate();

    if(m === 12 && d >= 4 && d <= 9){
      return {
        id: "deepotsava",
        name: "🪔 Deepotsava Special",
        tagline: "Laksha Deepotsava & Lamp Glow — Full Festive Design Active",
        bg: "#1c0f05",
        surface: "#2b1607",
        accent: "#f59e0b",
        bannerGrad: "linear-gradient(130deg, #451a03 0%, #92400e 55%, #b45309 100%)",
        icon: "🪔",
        giftCoins: 35
      };
    }
    if(m === 12 && d >= 20 && d <= 24){
      return {
        id: "gita_jayanti",
        name: "✨ Gita Jayanti & Study Fest",
        tagline: "Focused Wisdom & Practice Festival Active",
        bg: "#0b132b",
        surface: "#1c2541",
        accent: "#eab308",
        bannerGrad: "linear-gradient(130deg, #1e1b4b 0%, #3730a3 60%, #b45309 100%)",
        icon: "✨",
        giftCoins: 30
      };
    }
    if(m === 12 && d >= 25 && d <= 30){
      return {
        id: "christmas",
        name: "🎄 Christmas Celebration",
        tagline: "Warm Festive Lights & Year-End Bonus Active",
        bg: "#092218",
        surface: "#113828",
        accent: "#ef4444",
        bannerGrad: "linear-gradient(130deg, #7f1d1d 0%, #14532d 65%, #b45309 100%)",
        icon: "🎄",
        giftCoins: 30
      };
    }
    if((m === 12 && d === 31) || (m === 1 && d <= 5)){
      return {
        id: "new_year",
        name: "🎆 New Year Fest",
        tagline: "New Year Fresh Start & Bonus Coins Active",
        bg: "#090d16",
        surface: "#111827",
        accent: "#facc15",
        bannerGrad: "linear-gradient(130deg, #1e293b 0%, #4c1d95 55%, #b45309 100%)",
        icon: "🎆",
        giftCoins: 35
      };
    }
    if(m === 1 && d >= 13 && d <= 16){
      return {
        id: "sankranti",
        name: "🌾 Makara Sankranti Fest",
        tagline: "Suggi & Harvest Celebration Active",
        bg: "#1b1404",
        surface: "#2e2208",
        accent: "#f59e0b",
        bannerGrad: "linear-gradient(130deg, #78350f 0%, #b45309 55%, #15803d 100%)",
        icon: "🌾",
        giftCoins: 30
      };
    }
    if(m === 3 && d >= 20 && d <= 31){
      return {
        id: "holi_ugadi",
        name: "🌸 Holi & Ugadi Fest",
        tagline: "Vibrant Colours & New Start Celebration Active",
        bg: "#1b0b24",
        surface: "#2d123b",
        accent: "#ec4899",
        bannerGrad: "linear-gradient(130deg, #831843 0%, #6d28d9 55%, #0f766e 100%)",
        icon: "🌸",
        giftCoins: 30
      };
    }
    if((m === 8 && d >= 20) || (m === 9 && d <= 10)){
      return {
        id: "ganesha",
        name: "🪔 Ganesh Chaturthi Fest",
        tagline: "Grand Festival Lights & Modak Gold Theme Active",
        bg: "#260f04",
        surface: "#3d1807",
        accent: "#f97316",
        bannerGrad: "linear-gradient(130deg, #7c2d12 0%, #c2410c 55%, #eab308 100%)",
        icon: "🪔",
        giftCoins: 35
      };
    }
    if(m === 10 || m === 11){
      return {
        id: "deepavali",
        name: "🪔 Deepavali Lights Fest",
        tagline: "Festival of Lights & Deepa Glow Active",
        bg: "#1c0f05",
        surface: "#2b1607",
        accent: "#f59e0b",
        bannerGrad: "linear-gradient(130deg, #451a03 0%, #92400e 55%, #b45309 100%)",
        icon: "🪔",
        giftCoins: 35
      };
    }

    // Default active festive preview (Deepotsava style) so user can enjoy anytime or toggle off
    return {
      id: "deepotsava_mode",
      name: "🪔 Deepotsava Mode",
      tagline: "Auto Calendar Engine Ready · Deepotsava Theme Active",
      bg: "#1c0f05",
      surface: "#2b1607",
      accent: "#f59e0b",
      bannerGrad: "linear-gradient(130deg, #451a03 0%, #92400e 55%, #b45309 100%)",
      icon: "🪔",
      giftCoins: 35
    };
  }

  function isFestDecorOn(){
    var v = localStorage.getItem(FEST_ON_KEY);
    return v === null ? true : (v === "1");
  }

  function creditCoinsEverywhere(bonus){
    var add = Math.max(0, parseInt(bonus || 0, 10) || 0);
    if(add <= 0) return 0;

    var cur = 0;
    try {
      var raw = localStorage.getItem("spark_em_all_coins_v1");
      if(raw !== null && !isNaN(Number(raw))) cur = Math.max(0, parseInt(raw, 10));
    } catch(e){}

    var next = cur + add;
    try {
      localStorage.setItem("spark_em_all_coins_v1", String(next));
      localStorage.setItem("spark_em_last_dom_coins_v1", String(next));
    } catch(e){}

    try {
      var st = JSON.parse(localStorage.getItem("spark_em_shop_state_v4") || "null");
      if(st && typeof st === "object"){
        st.coins = next;
        localStorage.setItem("spark_em_shop_state_v4", JSON.stringify(st));
      }
    } catch(e){}

    var els = document.querySelectorAll("span, div, p, strong, b");
    for(var i = 0; i < els.length; i++){
      var el = els[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg") || el.closest("#sparkEventModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      if(/^\d+\s*coins?$/i.test((el.textContent || "").trim())){
        el.textContent = el.textContent.replace(/^\d+/, String(next));
      }
    }

    var bal = document.getElementById("sparkShopBalText");
    if(bal) bal.textContent = "Available Coins: " + next;
    return next;
  }

  function applyFestivalDesign(fest){
    var on = isFestDecorOn();
    if(!document.body) return;
    document.body.classList.toggle("spark-fest-active", on);
    document.body.classList.toggle("spark-fest-off", !on);

    if(on){
      document.body.style.setProperty("--fest-bg", fest.bg);
      document.body.style.setProperty("--fest-surface", fest.surface);
      document.body.style.setProperty("--fest-accent", fest.accent);
    } else {
      document.body.style.removeProperty("--fest-bg");
      document.body.style.removeProperty("--fest-surface");
      document.body.style.removeProperty("--fest-accent");
    }
  }

  function renderAutoFestivalUI(){
    var now = new Date();
    var fest = detectFestivalByDate(now);
    applyFestivalDesign(fest);

    var anchor = document.getElementById("sparkFastAttBtn") || document.getElementById("sparkEventsOpenBtn");
    var host = (anchor && anchor.parentNode && anchor.parentNode.parentNode) ? anchor.parentNode.parentNode : null;
    if(!host) return;

    var lampBar = document.getElementById("sparkDeepaLampBar");
    if(!lampBar){
      lampBar = document.createElement("div");
      lampBar.id = "sparkDeepaLampBar";
      host.appendChild(lampBar);
    }
    var ic = fest.icon || "🪔";
    lampBar.innerHTML =
      '<span class="spark-deepa-flame">' + ic + '</span>' +
      '<span class="spark-deepa-flame">' + ic + '</span>' +
      '<span class="spark-deepa-flame">' + ic + '</span>' +
      '<span class="spark-deepa-flame">' + ic + '</span>' +
      '<span class="spark-deepa-flame">' + ic + '</span>' +
      '<span class="spark-deepa-flame">' + ic + '</span>';

    var card = document.getElementById("sparkFestAutoCard");
    if(!card){
      card = document.createElement("div");
      card.id = "sparkFestAutoCard";
      host.appendChild(card);
    }
    card.style.background = fest.bannerGrad;

    var giftKey = DEEP_GIFT_KEY + "_" + fest.id;
    var claimedGift = localStorage.getItem(giftKey) === "1";

    card.innerHTML =
      '<div class="spark-fest-auto-head">' +
        '<div>' +
          '<div class="spark-fest-auto-title">' + fest.name + '</div>' +
          '<div class="spark-fest-auto-sub">' + fest.tagline + '</div>' +
        '</div>' +
        '<div style="display:flex;gap:6px;">' +
          '<button id="sparkFestGiftClaimBtn" type="button" class="spark-fest-act-btn gold">' + (claimedGift ? "Claimed" : ("🎁 +" + fest.giftCoins)) + '</button>' +
          '<button id="sparkFestDecorToggle" type="button" class="spark-fest-act-btn">' + (isFestDecorOn() ? "Decor ON" : "Decor OFF") + '</button>' +
        '</div>' +
      '</div>' +
      '<div id="sparkFestAutoMsg" style="font-size:11.5px;font-weight:800;color:#fef08a;margin-top:6px;"></div>';

    var gBtn = document.getElementById("sparkFestGiftClaimBtn");
    if(gBtn){
      gBtn.disabled = claimedGift;
      gBtn.onclick = function(){
        if(localStorage.getItem(giftKey) === "1") return;
        try { localStorage.setItem(giftKey, "1"); } catch(e){}
        var total = creditCoinsEverywhere(fest.giftCoins);
        var m = document.getElementById("sparkFestAutoMsg");
        if(m) m.textContent = fest.name + " Gift: +" + fest.giftCoins + " Coins added! Total: " + total;
        renderAutoFestivalUI();
      };
    }

    var tBtn = document.getElementById("sparkFestDecorToggle");
    if(tBtn){
      tBtn.onclick = function(){
        var next = !isFestDecorOn();
        try { localStorage.setItem(FEST_ON_KEY, next ? "1" : "0"); } catch(e){}
        renderAutoFestivalUI();
      };
    }

    // Also add Deepotsava quest inside Events modal
    var evList = document.getElementById("sparkEvList");
    if(evList && !document.getElementById("sparkDeepQuestRow")){
      var st = { progress: {}, claimed: {} };
      try { st = JSON.parse(localStorage.getItem(EV_KEY) || "null") || st; } catch(e){}
      st.progress = st.progress || {};
      st.claimed = st.claimed || {};
      var p = Math.min(DEEP_GOAL, Math.max(0, parseInt(st.progress[DEEP_EV_ID] || 0, 10) || 0));
      var done = p >= DEEP_GOAL;
      var clm = Boolean(st.claimed[DEEP_EV_ID]);
      var pct = Math.min(100, Math.round((p / DEEP_GOAL) * 100));

      var row = document.createElement("div");
      row.id = "sparkDeepQuestRow";
      row.className = "spark-ev-box";
      row.style.borderColor = "#f59e0b";
      row.style.background = "#fffbeb";
      row.innerHTML =
        '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">' +
          '<div><div style="font-size:14px;font-weight:800;color:#92400e;">' + fest.name + ' Challenge</div>' +
          '<div style="font-size:12px;color:#78350f;margin-top:2px;">Complete 8 steps for festival bonus coins.</div></div>' +
          '<span style="font-size:11.5px;font-weight:800;color:#b45309;white-space:nowrap;">+' + DEEP_REWARD + ' Coins</span>' +
        '</div>' +
        '<div class="spark-ev-prog-wrap"><div class="spark-ev-prog-bar" style="width:' + pct + '%;background:#d97706;"></div></div>' +
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">' +
          '<span style="font-size:12px;font-weight:700;color:#78350f;">Progress: ' + p + ' / ' + DEEP_GOAL + '</span>' +
          '<div id="sparkDeepQuestBtns" style="display:flex;gap:6px;"></div>' +
        '</div>';

      evList.insertBefore(row, evList.firstChild);

      var bWrap = document.getElementById("sparkDeepQuestBtns");
      if(bWrap){
        if(!done){
          var plusB = document.createElement("button");
          plusB.type = "button";
          plusB.className = "spark-ev-btn";
          plusB.textContent = "+1 Step";
          plusB.onclick = function(){
            var cur = { progress: {}, claimed: {} };
            try { cur = JSON.parse(localStorage.getItem(EV_KEY) || "null") || cur; } catch(e){}
            cur.progress = cur.progress || {};
            cur.progress[DEEP_EV_ID] = Math.min(DEEP_GOAL, (parseInt(cur.progress[DEEP_EV_ID] || 0, 10) || 0) + 1);
            try { localStorage.setItem(EV_KEY, JSON.stringify(cur)); } catch(e){}
            if(row.parentNode) row.parentNode.removeChild(row);
            renderAutoFestivalUI();
          };
          bWrap.appendChild(plusB);
        }

        var clmB = document.createElement("button");
        clmB.type = "button";
        clmB.className = "spark-ev-btn " + (clm ? "claimed" : (done ? "claim" : ""));
        clmB.textContent = clm ? "Claimed" : (done ? ("Claim +" + DEEP_REWARD) : "Locked");
        clmB.disabled = !done || clm;
        clmB.onclick = function(){
          var cur = { progress: {}, claimed: {} };
          try { cur = JSON.parse(localStorage.getItem(EV_KEY) || "null") || cur; } catch(e){}
          cur.progress = cur.progress || {};
          cur.claimed = cur.claimed || {};
          if((parseInt(cur.progress[DEEP_EV_ID] || 0, 10) || 0) < DEEP_GOAL || cur.claimed[DEEP_EV_ID]) return;
          cur.claimed[DEEP_EV_ID] = true;
          try { localStorage.setItem(EV_KEY, JSON.stringify(cur)); } catch(e){}
          var tot = creditCoinsEverywhere(DEEP_REWARD);
          var msg = document.getElementById("sparkEvMsg");
          if(msg) msg.textContent = "Claimed +" + DEEP_REWARD + " festival coins! Total: " + tot;
          if(row.parentNode) row.parentNode.removeChild(row);
          renderAutoFestivalUI();
        };
        bWrap.appendChild(clmB);
      }
    }
  }

  if(document.readyState === "loading"){
    document.addEventListener("DOMContentLoaded", renderAutoFestivalUI);
  } else {
    renderAutoFestivalUI();
  }
  setInterval(renderAutoFestivalUI, 1000);
})();
</script>
<!-- SPARK_AUTO_FEST_TIME_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", auto_fest_block + "\n</body>", 1)
else:
    html = html + auto_fest_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add time-by-time auto calendar festival engine with full Deepotsava design and gift" && git push')
print("AUTO TIME FESTIVAL + DEEPOTSAVA DESIGN PUSHED! v=", ver)
