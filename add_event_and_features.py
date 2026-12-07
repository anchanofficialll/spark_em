import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_EVENTS_FEATURES_START -->.*?<!-- SPARK_EVENTS_FEATURES_END -->', '', html, flags=re.S)

event_feature_block = r"""
<!-- SPARK_EVENTS_FEATURES_START -->
<style id="sparkEventsFeaturesCss">
  #sparkEventsOpenBtn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 9px 14px;
    border-radius: 12px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    border: 1px solid rgba(250, 204, 21, 0.45);
    background: #1d4ed8;
    color: #ffffff;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22);
  }
  #sparkEventModalBg {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 99999;
    background: rgba(15, 23, 42, 0.85);
    align-items: center;
    justify-content: center;
    padding: 12px;
  }
  #sparkEventModalBg.open {
    display: flex !important;
  }
  #sparkEventCard {
    width: 100%;
    max-width: 490px;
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
  .spark-ev-box {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 10px;
  }
  .spark-ev-prog-wrap {
    width: 100%;
    height: 9px;
    background: #e2e8f0;
    border-radius: 999px;
    overflow: hidden;
    margin: 8px 0;
  }
  .spark-ev-prog-bar {
    height: 100%;
    width: 0%;
    background: #16a34a;
    transition: width 0.3s ease;
  }
  .spark-ev-btn {
    padding: 8px 12px;
    border-radius: 10px;
    border: none;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
    background: #0f172a;
    color: #ffffff;
  }
  .spark-ev-btn.claim {
    background: #16a34a;
    color: #ffffff;
  }
  .spark-ev-btn.claimed {
    background: #cbd5e1;
    color: #334155;
    cursor: default;
  }
  .spark-ref-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    margin-top: 8px;
  }
  .spark-ref-chip {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 8px;
    font-size: 11.5px;
  }
</style>

<div id="sparkEventModalBg" aria-hidden="true">
  <div id="sparkEventCard">
    <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:1px solid #e5e7eb;margin-bottom:10px;">
      <div>
        <div style="font-size:16px;font-weight:800;color:#0f172a;">Live Events &amp; Lab Tools</div>
        <div id="sparkEvTimerText" style="font-size:12px;font-weight:700;color:#b45309;">Event Window Active</div>
      </div>
      <button id="sparkEventCloseBtn" type="button" style="padding:6px 10px;border-radius:9px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-weight:800;cursor:pointer;">✕</button>
    </div>

    <div id="sparkEvList"></div>

    <div class="spark-ev-box">
      <div style="font-size:13.5px;font-weight:800;color:#0f172a;">Electronic Mechanic Quick Reference</div>
      <div class="spark-ref-grid">
        <div class="spark-ref-chip"><b>Ohm's Law</b><br>V = I × R · I = V / R</div>
        <div class="spark-ref-chip"><b>Electrical Power</b><br>P = V × I = I²R = V²/R</div>
        <div class="spark-ref-chip"><b>Resistors</b><br>Series: R₁ + R₂ · Parallel: (R₁R₂)/(R₁+R₂)</div>
        <div class="spark-ref-chip"><b>Capacitor / Reactance</b><br>Xc = 1 / (2πfC) · XL = 2πfL</div>
      </div>
    </div>

    <div id="sparkEvMsg" style="font-size:12px;font-weight:700;color:#15803d;min-height:18px;"></div>
  </div>
</div>

<script>
(function(){
  if(window.__sparkEventsInit) return;
  window.__sparkEventsInit = true;

  var EV_KEY = "spark_em_events_state_v1";
  var ALL_COIN_KEY = "spark_em_all_coins_v1";
  var SHOP_KEY = "spark_em_shop_state_v4";

  var EVENTS = [
    {
      id: "ev_sprint_10",
      title: "Circuit Sprint Challenge",
      desc: "Complete 10 practice steps in this event to earn bonus coins.",
      goal: 10,
      rewardCoins: 20
    },
    {
      id: "ev_mastery_20",
      title: "ITI Theory Marathon",
      desc: "Hit 20 practice steps to unlock a bigger coin drop.",
      goal: 20,
      rewardCoins: 35
    },
    {
      id: "ev_shop_explorer",
      title: "Lab Gear Customizer",
      desc: "Check or equip items in Theme Shop & finish 5 sprint steps.",
      goal: 5,
      rewardCoins: 15
    }
  ];

  function readEvState(){
    try {
      var d = JSON.parse(localStorage.getItem(EV_KEY) || "null");
      if(d && typeof d === "object"){
        d.progress = (d.progress && typeof d.progress === "object") ? d.progress : {};
        d.claimed = (d.claimed && typeof d.claimed === "object") ? d.claimed : {};
        return d;
      }
    } catch(e){}
    return { progress: {}, claimed: {} };
  }

  function writeEvState(d){
    try { localStorage.setItem(EV_KEY, JSON.stringify(d)); } catch(e){}
  }

  function addCoinsToApp(bonus){
    var add = Math.max(0, parseInt(bonus || 0, 10) || 0);
    if(add <= 0) return 0;

    var cur = 0;
    try {
      var raw = localStorage.getItem(ALL_COIN_KEY);
      if(raw !== null && !isNaN(Number(raw))) cur = Math.max(0, parseInt(raw, 10));
    } catch(e){}

    if(typeof window.__sparkGetAllCoins === "function"){
      cur = Math.max(cur, parseInt(window.__sparkGetAllCoins() || 0, 10));
    }

    var next = cur + add;
    try { localStorage.setItem(ALL_COIN_KEY, String(next)); } catch(e){}
    try { localStorage.setItem("spark_em_last_dom_coins_v1", String(next)); } catch(e){}

    var st = null;
    try { st = JSON.parse(localStorage.getItem(SHOP_KEY) || "null"); } catch(e){}
    if(st && typeof st === "object"){
      st.coins = next;
      try { localStorage.setItem(SHOP_KEY, JSON.stringify(st)); } catch(e){}
    }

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

  function renderEvents(){
    var listEl = document.getElementById("sparkEvList");
    if(!listEl) return;
    var st = readEvState();
    listEl.innerHTML = "";

    EVENTS.forEach(function(ev){
      var prog = Math.min(ev.goal, Math.max(0, parseInt(st.progress[ev.id] || 0, 10) || 0));
      var done = prog >= ev.goal;
      var claimed = Boolean(st.claimed[ev.id]);
      var pct = Math.min(100, Math.round((prog / ev.goal) * 100));

      var box = document.createElement("div");
      box.className = "spark-ev-box";

      var top = document.createElement("div");
      top.style.cssText = "display:flex;justify-content:space-between;align-items:flex-start;gap:8px;";
      top.innerHTML = '<div><div style="font-size:14px;font-weight:800;color:#0f172a;">' + ev.title + '</div>' +
                      '<div style="font-size:12px;color:#475569;margin-top:2px;">' + ev.desc + '</div></div>' +
                      '<span style="font-size:11.5px;font-weight:800;color:#b45309;white-space:nowrap;">+' + ev.rewardCoins + ' Coins</span>';

      var pWrap = document.createElement("div");
      pWrap.className = "spark-ev-prog-wrap";
      var pBar = document.createElement("div");
      pBar.className = "spark-ev-prog-bar";
      pBar.style.width = pct + "%";
      pWrap.appendChild(pBar);

      var foot = document.createElement("div");
      foot.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;";

      var pLbl = document.createElement("span");
      pLbl.style.cssText = "font-size:12px;font-weight:700;color:#334155;";
      pLbl.textContent = "Progress: " + prog + " / " + ev.goal;

      var actGroup = document.createElement("div");
      actGroup.style.cssText = "display:flex;gap:6px;";

      if(!done){
        var stepBtn = document.createElement("button");
        stepBtn.type = "button";
        stepBtn.className = "spark-ev-btn";
        stepBtn.textContent = "+1 Progress";
        stepBtn.onclick = function(){
          var curSt = readEvState();
          var curP = Math.min(ev.goal, (parseInt(curSt.progress[ev.id] || 0, 10) || 0) + 1);
          curSt.progress[ev.id] = curP;
          writeEvState(curSt);
          renderEvents();
        };
        actGroup.appendChild(stepBtn);
      }

      var claimBtn = document.createElement("button");
      claimBtn.type = "button";
      claimBtn.className = "spark-ev-btn " + (claimed ? "claimed" : (done ? "claim" : ""));
      claimBtn.textContent = claimed ? "Claimed" : (done ? ("Claim +" + ev.rewardCoins) : "Locked");
      claimBtn.disabled = !done || claimed;
      claimBtn.onclick = function(){
        var curSt = readEvState();
        var curP = parseInt(curSt.progress[ev.id] || 0, 10) || 0;
        if(curP < ev.goal || curSt.claimed[ev.id]) return;
        curSt.claimed[ev.id] = true;
        writeEvState(curSt);
        var total = addCoinsToApp(ev.rewardCoins);
        var msg = document.getElementById("sparkEvMsg");
        if(msg){
          msg.style.color = "#15803d";
          msg.textContent = "Claimed +" + ev.rewardCoins + " coins! Total balance: " + total;
        }
        renderEvents();
      };
      actGroup.appendChild(claimBtn);

      foot.appendChild(pLbl);
      foot.appendChild(actGroup);

      box.appendChild(top);
      box.appendChild(pWrap);
      box.appendChild(foot);
      listEl.appendChild(box);
    });
  }

  function openEventsModal(){
    var bg = document.getElementById("sparkEventModalBg");
    if(!bg) return;
    var msg = document.getElementById("sparkEvMsg");
    if(msg) msg.textContent = "";
    renderEvents();
    bg.classList.add("open");
  }

  function placeEventsButton(){
    if(document.getElementById("sparkEventsOpenBtn")) return;
    var fastBtn = document.getElementById("sparkFastAttBtn");
    var anchor = fastBtn;
    if(!anchor){
      var all = document.querySelectorAll("button, a, div[role='button']");
      for(var i = 0; i < all.length; i++){
        if((all[i].innerText || "").trim().toLowerCase().indexOf("leaderboard") !== -1){
          anchor = all[i];
          break;
        }
      }
    }
    if(anchor && anchor.parentNode){
      var btn = document.createElement("button");
      btn.id = "sparkEventsOpenBtn";
      btn.type = "button";
      btn.textContent = "Events & Tools";
      btn.onclick = openEventsModal;
      anchor.parentNode.style.display = "flex";
      anchor.parentNode.style.flexWrap = "wrap";
      anchor.parentNode.style.gap = "10px";
      anchor.parentNode.insertBefore(btn, anchor.nextSibling);
    }
  }

  // Advance event progress automatically when user clicks chapters or submits answers
  document.addEventListener("click", function(e){
    var t = e.target && e.target.closest ? e.target.closest("button, a, div[role='button']") : null;
    if(!t) return;
    if(t.closest("#sparkEventModalBg") || t.closest("#sparkShopModalBg") || t.closest("#sparkSecretModalBg")) return;
    var txt = (t.innerText || "").trim().toLowerCase();
    if(txt.indexOf("chapter") !== -1 || txt.indexOf("start") !== -1 || txt.indexOf("check") !== -1 || txt.indexOf("submit") !== -1 || txt.indexOf("next") !== -1){
      var st = readEvState();
      EVENTS.forEach(function(ev){
        if(!st.claimed[ev.id]){
          var cur = parseInt(st.progress[ev.id] || 0, 10) || 0;
          if(cur < ev.goal) st.progress[ev.id] = cur + 1;
        }
      });
      writeEvState(st);
    }
  }, true);

  function bootEvents(){
    var closeBtn = document.getElementById("sparkEventCloseBtn");
    if(closeBtn){
      closeBtn.onclick = function(){
        var bg = document.getElementById("sparkEventModalBg");
        if(bg) bg.classList.remove("open");
      };
    }
    placeEventsButton();
  }

  if(document.readyState === "loading"){
    document.addEventListener("DOMContentLoaded", bootEvents);
  } else {
    bootEvents();
  }
  setInterval(placeEventsButton, 1000);
})();
</script>
<!-- SPARK_EVENTS_FEATURES_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", event_feature_block + "\n</body>", 1)
else:
    html = html + event_feature_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Live Events challenges, coin rewards, and Electronic Mechanic quick reference tools" && git push')
print("EVENTS & FEATURES PUSHED! v=", ver)
