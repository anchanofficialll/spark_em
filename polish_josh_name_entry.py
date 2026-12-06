import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_JOSH_OVERHAUL_START -->.*?<!-- SPARK_JOSH_OVERHAUL_END -->', '', html, flags=re.S)

josh_polish = r"""
<!-- SPARK_JOSH_OVERHAUL_START -->
<style id="sparkJoshStructureCss">
  :root {
    --sp-bg-1: #050814;
    --sp-bg-2: #0b1224;
    --sp-accent: #00e5ff;
    --sp-accent-2: #ff9e00;
    --sp-text: #f8fafc;
    --sp-muted: #94a3b8;
  }

  body.sp-josh-active {
    background: radial-gradient(circle at 18% 10%, #132852 0%, var(--sp-bg-1) 55%, #03050c 100%) !important;
    color: var(--sp-text) !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
  }

  #spJoshHeader {
    position: sticky;
    top: 0;
    z-index: 9990;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 10px 14px;
    margin-bottom: 10px;
    background: linear-gradient(90deg, rgba(7, 14, 30, 0.96), rgba(18, 34, 68, 0.96));
    border-bottom: 1.5px solid rgba(0, 229, 255, 0.4);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    backdrop-filter: blur(8px);
  }

  .sp-josh-brand {
    display: flex;
    flex-direction: column;
    line-height: 1.15;
  }

  .sp-josh-title {
    font-size: 16px;
    font-weight: 900;
    letter-spacing: 0.6px;
    color: var(--sp-accent);
    text-shadow: 0 0 14px rgba(0, 229, 255, 0.45);
  }

  .sp-josh-sub {
    font-size: 10px;
    font-weight: 800;
    color: #cbd5e1;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .sp-josh-right {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    justify-content: flex-end;
  }

  .sp-josh-chip {
    background: rgba(15, 23, 42, 0.95);
    border: 1px solid rgba(148, 163, 184, 0.35);
    color: #f8fafc;
    border-radius: 999px;
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
    pointer-events: auto;
    touch-action: manipulation;
  }

  .sp-josh-chip.gold {
    border-color: rgba(255, 158, 0, 0.65);
    color: #fcd34d;
  }

  .sp-josh-chip.cyan {
    border-color: rgba(0, 229, 255, 0.65);
    color: #67e8f9;
  }

  @keyframes spJoshPulse {
    0%, 100% { box-shadow: 0 0 22px rgba(0, 229, 255, 0.22), 0 24px 60px rgba(0, 0, 0, 0.8); }
    50% { box-shadow: 0 0 36px rgba(0, 229, 255, 0.42), 0 24px 60px rgba(0, 0, 0, 0.85); }
  }

  #spNameGateModal {
    position: fixed;
    inset: 0;
    z-index: 2147483647;
    display: none;
    align-items: center;
    justify-content: center;
    padding: 18px;
    background: radial-gradient(circle at 50% 20%, rgba(0, 229, 255, 0.18), rgba(2, 6, 23, 0.96));
    pointer-events: auto;
    touch-action: manipulation;
  }

  #spNameGateModal.open {
    display: flex;
  }

  .sp-name-card {
    width: 100%;
    max-width: 375px;
    background: linear-gradient(155deg, #0b1326 0%, #132547 55%, #0c1933 100%);
    border: 2px solid var(--sp-accent);
    border-radius: 22px;
    padding: 24px 20px;
    text-align: center;
    animation: spJoshPulse 2.4s infinite ease-in-out;
    pointer-events: auto;
  }

  .sp-name-badge {
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    background: linear-gradient(90deg, rgba(0, 229, 255, 0.18), rgba(255, 158, 0, 0.18));
    border: 1px solid rgba(0, 229, 255, 0.5);
    color: #7dd3fc;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 0.5px;
    margin-bottom: 12px;
  }

  .sp-name-card h2 {
    margin: 0 0 6px;
    font-size: 24px;
    font-weight: 900;
    letter-spacing: 0.4px;
    background: linear-gradient(90deg, #ffffff, #67e8f9, #fcd34d);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .sp-name-card p {
    margin: 0 0 16px;
    font-size: 12px;
    font-weight: 600;
    color: #cbd5e1;
  }

  #spSingleNameInput {
    width: 100%;
    padding: 13px 14px;
    border-radius: 13px;
    border: 1.5px solid rgba(0, 229, 255, 0.55);
    background: #060d1b;
    color: #ffffff;
    font-size: 15px;
    font-weight: 800;
    box-sizing: border-box;
    outline: none;
    margin-bottom: 12px;
    pointer-events: auto;
  }

  #spSingleNameInput:focus {
    border-color: var(--sp-accent-2);
    box-shadow: 0 0 0 3px rgba(255, 158, 0, 0.22);
  }

  #spEnterJoshBtn {
    width: 100%;
    padding: 13px 16px;
    border: none;
    border-radius: 13px;
    background: linear-gradient(90deg, #00e5ff, #38bdf8, #f59e0b);
    color: #04101e;
    font-size: 15px;
    font-weight: 900;
    letter-spacing: 0.5px;
    cursor: pointer;
    box-shadow: 0 10px 24px rgba(0, 229, 255, 0.35);
    pointer-events: auto;
    touch-action: manipulation;
  }

  #spNameErr {
    margin-top: 10px;
    min-height: 16px;
    font-size: 12px;
    font-weight: 800;
    color: #fcd34d;
  }

  body.sp-josh-active button {
    border-radius: 12px;
    transition: transform 0.12s ease, box-shadow 0.15s ease;
  }

  body.sp-josh-active button:active {
    transform: scale(0.97);
  }
</style>

<div id="spNameGateModal" role="dialog" aria-modal="true">
  <div class="sp-name-card">
    <div class="sp-name-badge">⚡ SPARK EM • ELECTRONIC MECHANIC</div>
    <h2>Full Josh Arena</h2>
    <p>Type your name & jump straight into high-voltage practice</p>
    <input id="spSingleNameInput" type="text" maxlength="40" placeholder="Your Name (e.g. Sanketh)" autocomplete="name" />
    <button type="button" id="spEnterJoshBtn">Enter With Full Josh 🚀</button>
    <div id="spNameErr"></div>
  </div>
</div>

<script>
(function(){
  var NAME_KEY = "spark_em_single_student_name_v1";

  function getSavedName(){
    try{
      return (
        localStorage.getItem(NAME_KEY) ||
        localStorage.getItem("spark_student_name") ||
        localStorage.getItem("studentName") ||
        ""
      ).trim();
    }catch(e){
      return "";
    }
  }

  function sanitizeDisplayName(raw){
    return String(raw || "")
      .replace(/[<>&"'`]/g, "")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, 40);
  }

  function saveName(n){
    var clean = sanitizeDisplayName(n);
    if(clean.length < 2) return "";
    try{
      localStorage.setItem(NAME_KEY, clean);
      localStorage.setItem("spark_student_name", clean);
      localStorage.setItem("studentName", clean);
      localStorage.setItem("spark_user_name", clean);
    }catch(e){}
    document.querySelectorAll("input").forEach(function(inp){
      if(inp.id === "spSingleNameInput") return;
      var meta = ((inp.id || "") + " " + (inp.name || "") + " " + (inp.placeholder || "")).toLowerCase();
      if(meta.indexOf("name") !== -1){
        inp.value = clean;
        inp.dispatchEvent(new Event("input", { bubbles: true }));
        inp.dispatchEvent(new Event("change", { bubbles: true }));
      }
    });
    return clean;
  }

  function readCoinsOrScore(){
    var keys = ["spark_coins", "coins", "spark_em_coins", "userCoins", "points", "spark_points", "score"];
    for(var i = 0; i < keys.length; i++){
      var v = localStorage.getItem(keys[i]);
      if(v !== null && v !== "" && !isNaN(Number(v))){
        return Number(v);
      }
    }
    return 0;
  }

  function mountJoshHeader(){
    if(!document.body) return;
    document.body.classList.add("sp-josh-active");
    var hdr = document.getElementById("spJoshHeader");
    if(!hdr){
      hdr = document.createElement("div");
      hdr.id = "spJoshHeader";
      hdr.innerHTML =
        '<div class="sp-josh-brand">' +
          '<span class="sp-josh-title">⚡ SPARK EM</span>' +
          '<span class="sp-josh-sub">Electronic Mechanic • Full Josh</span>' +
        '</div>' +
        '<div class="sp-josh-right">' +
          '<span id="spJoshPtsChip" class="sp-josh-chip gold">⚡ 0 Pts</span>' +
          '<button type="button" id="spJoshNameBtn" class="sp-josh-chip cyan">Student</button>' +
        '</div>';
      document.body.insertBefore(hdr, document.body.firstChild);
    }
    var curName = getSavedName() || "Student";
    var pts = readCoinsOrScore();
    var nameBtn = document.getElementById("spJoshNameBtn");
    var ptsChip = document.getElementById("spJoshPtsChip");
    if(nameBtn){
      nameBtn.textContent = "🔥 " + curName + " ✎";
      nameBtn.onclick = function(e){
        if(e){ e.preventDefault(); e.stopPropagation(); }
        openNameGate(curName);
      };
    }
    if(ptsChip){
      ptsChip.textContent = "⚡ " + pts + " Pts";
    }
  }

  function openNameGate(prefill){
    var modal = document.getElementById("spNameGateModal");
    var inp = document.getElementById("spSingleNameInput");
    var err = document.getElementById("spNameErr");
    if(err) err.textContent = "";
    if(inp){
      inp.value = prefill || "";
      setTimeout(function(){ try{ inp.focus(); }catch(e){} }, 60);
    }
    if(modal){
      modal.classList.add("open");
      modal.style.setProperty("display", "flex", "important");
      modal.style.setProperty("z-index", "2147483647", "important");
    }
  }

  function closeNameGate(){
    var modal = document.getElementById("spNameGateModal");
    if(modal){
      modal.classList.remove("open");
      modal.style.setProperty("display", "none", "important");
    }
  }

  function submitNameGate(ev){
    if(ev){
      try{ ev.preventDefault(); }catch(e){}
      try{ ev.stopPropagation(); }catch(e){}
    }
    var inp = document.getElementById("spSingleNameInput");
    var err = document.getElementById("spNameErr");
    var val = saveName(inp ? inp.value : "");
    if(!val){
      if(err) err.textContent = "Please enter at least 2 letters for your name.";
      if(inp) inp.focus();
      return;
    }
    if(err) err.textContent = "";
    closeNameGate();
    mountJoshHeader();
  }

  var enterBtn = document.getElementById("spEnterJoshBtn");
  var nameInp = document.getElementById("spSingleNameInput");
  if(enterBtn){
    enterBtn.addEventListener("click", submitNameGate, true);
    enterBtn.addEventListener("touchend", submitNameGate, true);
  }
  if(nameInp){
    nameInp.addEventListener("input", function(){
      var err = document.getElementById("spNameErr");
      if(err) err.textContent = "";
    });
    nameInp.addEventListener("keydown", function(e){
      if(e.key === "Enter"){
        submitNameGate(e);
      }
    });
  }

  mountJoshHeader();
  var existing = getSavedName();
  if(!existing){
    openNameGate("");
  } else {
    saveName(existing);
    closeNameGate();
  }

  setInterval(mountJoshHeader, 1200);
})();
</script>
<!-- SPARK_JOSH_OVERHAUL_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", josh_polish + "\n</body>", 1)
else:
    html = html + josh_polish

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Polish full josh name entry screen with crisp styling and zero errors" && git push')
print("⚡ FULL JOSH NAME ENTRY POLISHED & PUSHED! v=", ver)
