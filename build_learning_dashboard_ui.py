import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_LEARN_DASHBOARD_START -->.*?<!-- SPARK_LEARN_DASHBOARD_END -->', '', html, flags=re.S)

dash_block = r"""
<!-- SPARK_LEARN_DASHBOARD_START -->
<style id="sparkLearnDashCss">
  :root {
    --ld-bg: #f6f3ee;
    --ld-surface: #ffffff;
    --ld-navy: #142238;
    --ld-navy-2: #1d2f4b;
    --ld-coral: #ee866c;
    --ld-text: #182230;
    --ld-muted: #64748b;
    --ld-border: rgba(24, 34, 48, 0.1);
  }

  /* Hide old sticky dark top bars so the warm learning dashboard takes over cleanly */
  #n9TopBar, #spJoshHeader, .sp-triple-group, #spTopBarDock {
    display: none !important;
  }

  body.sp-ld-active {
    background: var(--ld-bg) !important;
    color: var(--ld-text) !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
    margin: 0 !important;
    padding-bottom: 78px !important;
  }

  #spLearnShell {
    max-width: 460px;
    margin: 0 auto;
    padding: 16px 16px 24px;
    box-sizing: border-box;
  }

  .ld-top-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 16px;
  }

  .ld-greet {
    margin: 0;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.3px;
    color: var(--ld-text);
  }

  .ld-top-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .ld-avatar {
    width: 30px;
    height: 30px;
    border-radius: 999px;
    background: var(--ld-navy);
    color: #ffffff;
    font-size: 12px;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }

  .ld-streak-pill {
    background: #ffffff;
    border: 1px solid var(--ld-border);
    border-radius: 999px;
    padding: 6px 11px;
    font-size: 12px;
    font-weight: 700;
    color: var(--ld-text);
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
  }

  .ld-hero-card {
    background: linear-gradient(145deg, var(--ld-navy) 0%, var(--ld-navy-2) 100%);
    color: #ffffff;
    border-radius: 22px;
    padding: 18px;
    margin-bottom: 20px;
    box-shadow: 0 12px 26px rgba(20, 34, 56, 0.16);
  }

  .ld-hero-kicker {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    color: #94a3b8;
    margin-bottom: 6px;
  }

  .ld-hero-title {
    margin: 0 0 6px;
    font-size: 20px;
    font-weight: 800;
    line-height: 1.25;
    color: #ffffff;
  }

  .ld-hero-sub {
    font-size: 13px;
    font-weight: 600;
    color: #cbd5e1;
    margin-bottom: 2px;
  }

  .ld-hero-mod {
    font-size: 12px;
    color: #94a3b8;
    margin-bottom: 14px;
  }

  .ld-prog-head {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    font-weight: 700;
    color: #e2e8f0;
    margin-bottom: 6px;
  }

  .ld-prog-track {
    height: 6px;
    width: 100%;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.14);
    overflow: hidden;
    margin-bottom: 16px;
  }

  .ld-prog-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--ld-coral), #f59e0b);
  }

  .ld-hero-actions {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .ld-cta-btn {
    border: none;
    border-radius: 999px;
    background: var(--ld-coral);
    color: #ffffff;
    font-size: 12px;
    font-weight: 800;
    padding: 10px 16px;
    cursor: pointer;
  }

  .ld-link-btn {
    border: none;
    background: transparent;
    color: #cbd5e1;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    padding: 6px 4px;
  }

  .ld-sec-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 18px 0 10px;
  }

  .ld-sec-title {
    margin: 0;
    font-size: 16px;
    font-weight: 800;
    color: var(--ld-text);
  }

  .ld-sec-meta {
    font-size: 12px;
    font-weight: 700;
    color: #2e856e;
    background: rgba(46, 133, 110, 0.1);
    padding: 4px 9px;
    border-radius: 999px;
  }

  .ld-goal-card {
    background: var(--ld-surface);
    border: 1px solid var(--ld-border);
    border-radius: 18px;
    padding: 14px;
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 18px;
  }

  .ld-ring {
    width: 66px;
    height: 66px;
    border-radius: 999px;
    background: conic-gradient(var(--ld-navy) 75%, #e2e8f0 0);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .ld-ring-inner {
    width: 52px;
    height: 52px;
    border-radius: 999px;
    background: var(--ld-surface);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    line-height: 1.1;
  }

  .ld-ring-inner b { font-size: 12px; font-weight: 800; color: var(--ld-text); }
  .ld-ring-inner span { font-size: 9px; color: var(--ld-muted); }

  .ld-bars {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .ld-bar-cols {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    align-items: end;
    gap: 8px;
    height: 44px;
  }

  .ld-bar {
    border-radius: 6px 6px 3px 3px;
    width: 100%;
  }

  .ld-day-labels {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 8px;
    text-align: center;
    font-size: 10px;
    color: var(--ld-muted);
    font-weight: 600;
  }

  .ld-topics-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
    margin-bottom: 18px;
  }

  .ld-topic-card {
    border-radius: 16px;
    padding: 14px 10px;
    text-align: left;
    border: 1px solid rgba(15, 23, 42, 0.06);
    cursor: pointer;
  }

  .ld-topic-card.c1 { background: #f8e5e1; }
  .ld-topic-card.c2 { background: #e3f1eb; }
  .ld-topic-card.c3 { background: #ece8f8; }

  .ld-topic-name {
    font-size: 13px;
    font-weight: 800;
    color: var(--ld-text);
    margin: 8px 0 2px;
  }

  .ld-topic-sub {
    font-size: 11px;
    color: var(--ld-muted);
    font-weight: 600;
  }

  .ld-rec-card {
    background: var(--ld-surface);
    border: 1px solid var(--ld-border);
    border-radius: 18px;
    padding: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    cursor: pointer;
  }

  .ld-feat-badge {
    display: inline-block;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 0.6px;
    padding: 3px 7px;
    border-radius: 6px;
    background: #fef3c7;
    color: #92400e;
    margin-bottom: 6px;
  }

  #spBottomNavBar {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 2147483636;
    background: #ffffff;
    border-top: 1px solid var(--ld-border);
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    padding: 8px 6px 10px;
    max-width: 460px;
    margin: 0 auto;
  }

  .ld-nav-btn {
    border: none;
    background: transparent;
    color: var(--ld-muted);
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
    padding: 4px 2px;
  }

  .ld-nav-btn.active {
    color: var(--ld-text);
    font-weight: 800;
  }
</style>

<div id="spLearnShell">
  <div class="ld-top-row">
    <h1 id="ldGreeting" class="ld-greet">Good morning, Student</h1>
    <div class="ld-top-right">
      <button type="button" id="ldAvatarBtn" class="ld-avatar" title="Profile">S</button>
      <span id="ldStreakBadge" class="ld-streak-pill">5 day streak</span>
    </div>
  </div>

  <section class="ld-hero-card">
    <div class="ld-hero-kicker">RESUME PRACTICE</div>
    <h2 class="ld-hero-title">Pick up where you left off</h2>
    <div class="ld-hero-sub">Electronic Mechanic ITI</div>
    <div class="ld-hero-mod">NIMI Question Bank • Trade Theory & Practical</div>
    <div class="ld-prog-head">
      <span id="ldProgText">62% Completed</span>
      <span id="ldPtsText">0 Pts</span>
    </div>
    <div class="ld-prog-track">
      <div id="ldProgBar" class="ld-prog-fill" style="width: 62%;"></div>
    </div>
    <div class="ld-hero-actions">
      <button type="button" id="ldContinueBtn" class="ld-cta-btn">Continue learning</button>
      <button type="button" id="ldSyllabusBtn" class="ld-link-btn">View modules</button>
    </div>
  </section>

  <div class="ld-sec-head">
    <h3 class="ld-sec-title">Your weekly goal</h3>
    <span class="ld-sec-meta">On track</span>
  </div>
  <div class="ld-goal-card">
    <div class="ld-ring">
      <div class="ld-ring-inner">
        <b>4/5 days</b>
        <span>Done</span>
      </div>
    </div>
    <div class="ld-bars">
      <div class="ld-bar-cols">
        <div class="ld-bar" style="height:45%;background:#ddd6fe;"></div>
        <div class="ld-bar" style="height:70%;background:#bae6fd;"></div>
        <div class="ld-bar" style="height:82%;background:#bae6fd;"></div>
        <div class="ld-bar" style="height:95%;background:#fecdd3;"></div>
        <div class="ld-bar" style="height:55%;background:#e2e8f0;"></div>
      </div>
      <div class="ld-day-labels">
        <span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span>
      </div>
      <div style="font-size:11px;color:#64748b;margin-top:2px;">Target: 30 min/day</div>
    </div>
  </div>

  <div class="ld-sec-head">
    <h3 class="ld-sec-title">Explore topics</h3>
    <button type="button" id="ldSeeAllBtn" class="ld-link-btn" style="color:#475569;">See all</button>
  </div>
  <div class="ld-topics-grid">
    <button type="button" class="ld-topic-card c1" data-topic="Analog">
      <div style="font-size:12px;font-weight:800;color:#be123c;">CIRCUITS</div>
      <div class="ld-topic-name">Analog</div>
      <div class="ld-topic-sub">Diodes &amp; Amps</div>
    </button>
    <button type="button" class="ld-topic-card c2" data-topic="Digital">
      <div style="font-size:12px;font-weight:800;color:#047857;">LOGIC</div>
      <div class="ld-topic-name">Digital</div>
      <div class="ld-topic-sub">Gates &amp; Flip-Flops</div>
    </button>
    <button type="button" class="ld-topic-card c3" data-topic="Systems">
      <div style="font-size:12px;font-weight:800;color:#5b21b6;">TRADE</div>
      <div class="ld-topic-name">Systems</div>
      <div class="ld-topic-sub">CRO &amp; Comm</div>
    </button>
  </div>

  <div class="ld-sec-head">
    <h3 class="ld-sec-title">Daily recommendation</h3>
  </div>
  <div id="ldRecCard" class="ld-rec-card">
    <div>
      <span class="ld-feat-badge">FEATURED</span>
      <div style="font-size:14px;font-weight:800;color:#182230;">NIMI Mock Drill: Electronic Mechanic</div>
      <div style="font-size:12px;color:#64748b;margin-top:2px;">15 min practice • Instant score update</div>
    </div>
    <div style="display:flex;align-items:flex-end;gap:4px;height:36px;">
      <span style="width:7px;height:55%;background:#93c5fd;border-radius:3px;"></span>
      <span style="width:7px;height:85%;background:#6ee7b7;border-radius:3px;"></span>
      <span style="width:7px;height:65%;background:#ddd6fe;border-radius:3px;"></span>
    </div>
  </div>
</div>

<nav id="spBottomNavBar" aria-label="Primary Navigation">
  <button type="button" class="ld-nav-btn active" data-nav="home">Home</button>
  <button type="button" class="ld-nav-btn" data-nav="learn">Learn</button>
  <button type="button" class="ld-nav-btn" data-nav="progress">Progress</button>
  <button type="button" class="ld-nav-btn" data-nav="profile">Profile</button>
</nav>

<script>
(function(){
  function getName(){
    return (
      localStorage.getItem("spark_em_single_student_name_v1") ||
      localStorage.getItem("spark_student_name") ||
      localStorage.getItem("studentName") ||
      "Student"
    ).trim();
  }

  function getPts(){
    var keys = ["points", "spark_points", "score", "spark_score", "spark_coins", "coins"];
    for(var i = 0; i < keys.length; i++){
      var v = localStorage.getItem(keys[i]);
      if(v !== null && v !== "" && !isNaN(Number(v))) return Number(v);
    }
    return 0;
  }

  function refreshDashboard(){
    if(!document.body) return;
    document.body.classList.add("sp-ld-active");
    var nm = getName() || "Student";
    var pts = getPts();
    var pct = Math.min(100, Math.max(12, 62 + Math.floor(pts / 10)));

    var gEl = document.getElementById("ldGreeting");
    var avEl = document.getElementById("ldAvatarBtn");
    var pTxt = document.getElementById("ldProgText");
    var ptsTxt = document.getElementById("ldPtsText");
    var barEl = document.getElementById("ldProgBar");

    if(gEl) gEl.textContent = "Good morning, " + nm;
    if(avEl) avEl.textContent = nm.charAt(0).toUpperCase() || "S";
    if(pTxt) pTxt.textContent = pct + "% Completed";
    if(ptsTxt) ptsTxt.textContent = pts + " Pts";
    if(barEl) barEl.style.width = pct + "%";
  }

  function openDrawerSafely(){
    if(typeof window.n9OpenDrawer === "function") window.n9OpenDrawer();
    else if(typeof window.sparkOpenMagDrawer === "function") window.sparkOpenMagDrawer();
  }

  var avBtn = document.getElementById("ldAvatarBtn");
  if(avBtn) avBtn.addEventListener("click", openDrawerSafely, true);

  document.querySelectorAll("#spBottomNavBar .ld-nav-btn").forEach(function(btn){
    btn.addEventListener("click", function(){
      document.querySelectorAll("#spBottomNavBar .ld-nav-btn").forEach(function(b){ b.classList.remove("active"); });
      btn.classList.add("active");
      var mode = btn.getAttribute("data-nav");
      if(mode === "profile"){
        openDrawerSafely();
      } else {
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });
  });

  var cBtn = document.getElementById("ldContinueBtn");
  var recCard = document.getElementById("ldRecCard");
  if(cBtn) cBtn.addEventListener("click", function(){ window.scrollTo({ top: 420, behavior: "smooth" }); });
  if(recCard) recCard.addEventListener("click", function(){ window.scrollTo({ top: 420, behavior: "smooth" }); });

  refreshDashboard();
  setInterval(refreshDashboard, 1200);
})();
</script>
<!-- SPARK_LEARN_DASHBOARD_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", dash_block + "\n</body>", 1)
else:
    html = html + dash_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Build warm learning dashboard UI inspired by reference layout" && git push')
print("LEARNING DASHBOARD UI PUSHED! v=", ver)
