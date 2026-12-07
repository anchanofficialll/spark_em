import base64, glob, json, os, re, time

print("=== 1. INSPECTING ALL FILES IN REPO ===")
for root, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if not d.startswith(".git") and d != "__pycache__"]
    for fn in sorted(files):
        if fn.endswith((".html", ".js", ".py", ".css")):
            fp = os.path.join(root, fn)
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                marks = []
                for kw in ["sparkShop", "sparkSecret", "sparkFastAtt", "sparkFly", "sparkTopProfile", "coins", "SPARK_"]:
                    if kw in content:
                        marks.append(kw)
                print(f"FILE: {fp} | bytes={len(content)} | matches={marks}")
            except Exception as e:
                print(f"FILE: {fp} | error={e}")

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

print("\n=== 2. CLEANING CONFLICTING PREVIOUS PATCH BLOCKS IN index.html ===")
blocks_to_remove = [
    r'<!-- SPARK_FIX_MAM_OPT_START -->.*?<!-- SPARK_FIX_MAM_OPT_END -->',
    r'<!-- SPARK_LEADERBOARD_FAST_ATT_START -->.*?<!-- SPARK_LEADERBOARD_FAST_ATT_END -->',
    r'<!-- SPARK_SHASHIKALA_UI_START -->.*?<!-- SPARK_SHASHIKALA_UI_END -->',
    r'<!-- SPARK_ABSENT_IMG_WA_START -->.*?<!-- SPARK_ABSENT_IMG_WA_END -->',
    r'<!-- SPARK_SECRET_FAST_ATT_START -->.*?<!-- SPARK_SECRET_FAST_ATT_END -->',
    r'<!-- SPARK_DIRECT_WA_REDIRECT_START -->.*?<!-- SPARK_DIRECT_WA_REDIRECT_END -->',
    r'<!-- SPARK_WEBVIEW_WA_FIX_START -->.*?<!-- SPARK_WEBVIEW_WA_FIX_END -->',
    r'<!-- SPARK_WA_NO_CANCEL_START -->.*?<!-- SPARK_WA_NO_CANCEL_END -->',
    r'<!-- SPARK_NO_BLOCK_WA_START -->.*?<!-- SPARK_NO_BLOCK_WA_END -->',
    r'<!-- SPARK_CUSTOM_REG_STUDENTS_START -->.*?<!-- SPARK_CUSTOM_REG_STUDENTS_END -->',
    r'<!-- SPARK_COIN_SHOP_55_START -->.*?<!-- SPARK_COIN_SHOP_55_END -->',
    r'<!-- SPARK_HARD_SHOP_SHUFFLE_START -->.*?<!-- SPARK_HARD_SHOP_SHUFFLE_END -->',
    r'<!-- SPARK_CLEAN_SHOP_V2_START -->.*?<!-- SPARK_CLEAN_SHOP_V2_END -->',
    r'<!-- SPARK_COIN_SYNC_SHOP_FIX_START -->.*?<!-- SPARK_COIN_SYNC_SHOP_FIX_END -->',
    r'<!-- SPARK_SHOP_BUY_FINAL_START -->.*?<!-- SPARK_SHOP_BUY_FINAL_END -->',
    r'<!-- SPARK_FORCE_SHOP_V3_START -->.*?<!-- SPARK_FORCE_SHOP_V3_END -->',
    r'<!-- SPARK_CLOUD_BACKUP_START -->.*?<!-- SPARK_CLOUD_BACKUP_END -->',
    r'<!-- SPARK_AUTO_NAME_RESTORE_START -->.*?<!-- SPARK_AUTO_NAME_RESTORE_END -->',
    r'<!-- SPARK_STUDENT_4DIGIT_AUTH_START -->.*?<!-- SPARK_STUDENT_4DIGIT_AUTH_END -->',
    r'<!-- SPARK_REMOVE_PROFILE_BTN_START -->.*?<!-- SPARK_REMOVE_PROFILE_BTN_END -->',
    r'<!-- SPARK_TOP_BOX_PROFILE_START -->.*?<!-- SPARK_TOP_BOX_PROFILE_END -->',
    r'<!-- SPARK_FLY_HEADER_START -->.*?<!-- SPARK_FLY_HEADER_END -->',
    r'<!-- SPARK_100_UNIFIED_APP_START -->.*?<!-- SPARK_100_UNIFIED_APP_END -->',
]
for pat in blocks_to_remove:
    html = re.sub(pat, '', html, flags=re.S)

# Also remove duplicate modal/button IDs if left over outside markers
for dup_id in [
    "sparkFastAttCss", "sparkFastAttBtn", "sparkSecretFastAttCss",
    "sparkSecretModalBg", "sparkCoinShop55Css", "sparkCleanShopV2Css",
    "sparkForceShopV3Css", "sparkShopModalBg", "sparkTopBoxProfileCss",
    "sparkTopProfileBar", "sparkFlyHeaderCss", "sparkFlyBackdrop", "sparkFlyMover"
]:
    html = re.sub(rf'<style[^>]*id=["\']?{re.escape(dup_id)}["\']?[^>]*>.*?</style>', '', html, flags=re.S)
    html = re.sub(rf'<div[^>]*id=["\']?{re.escape(dup_id)}["\']?[^>]*>.*?</div>', '', html, flags=re.S)
    html = re.sub(rf'<button[^>]*id=["\']?{re.escape(dup_id)}["\']?[^>]*>.*?</button>', '', html, flags=re.S)

unified_100_block = r"""
<!-- SPARK_100_UNIFIED_APP_START -->
<style id="sparkUnifiedCss">
  #sparkFastAttBtn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 9px 14px;
    border-radius: 12px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: #1e293b;
    color: #f8fafc;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  }
  #sparkTopProfileBar {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 10px;
    border-radius: 11px;
    background: rgba(15, 23, 42, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.35);
    color: #f8fafc;
    font-size: 12px;
    font-weight: 700;
    margin-top: 6px;
  }
  #sparkTopProfileLogoutBtn {
    padding: 4px 9px;
    border-radius: 8px;
    border: 1px solid rgba(248, 113, 113, 0.45);
    background: rgba(220, 38, 38, 0.22);
    color: #fecaca;
    font-size: 11px;
    font-weight: 800;
    cursor: pointer;
  }
  #sparkShopModalBg, #sparkSecretModalBg {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 99999;
    background: rgba(15, 23, 42, 0.84);
    align-items: center;
    justify-content: center;
    padding: 12px;
  }
  #sparkShopModalBg.open, #sparkSecretModalBg.open {
    display: flex !important;
  }
  #sparkShopCard, #sparkSecretCard {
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
  .spark-shop-btn {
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
  .spark-shop-btn.unlocked {
    background: #e2e8f0;
    color: #0f172a;
  }
  .spark-shop-btn.equipped {
    background: #16a34a;
    color: #ffffff;
  }
  .spark-sec-input {
    width: 100%;
    box-sizing: border-box;
    padding: 9px 11px;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    font-size: 13px;
    background: #ffffff;
    color: #0f172a;
    margin-bottom: 8px;
  }
  .spark-sec-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 10px;
    border: 1px solid #e2e8f0;
    border-radius: 11px;
    margin-bottom: 7px;
    background: #ffffff;
  }
  .spark-sec-row.is-absent {
    background: #fff5f5;
    border-color: #fecaca;
  }
  .spark-sec-row.is-present {
    background: #f0fdf4;
    border-color: #bbf7d0;
  }
  .spark-sec-actions button {
    padding: 6px 10px;
    border-radius: 8px;
    border: 1px solid #cbd5e1;
    font-size: 11.5px;
    font-weight: 700;
    cursor: pointer;
    background: #f8fafc;
    color: #0f172a;
    margin-left: 4px;
  }
  .spark-sec-actions button.abs-on {
    background: #dc2626;
    color: #fff;
    border-color: #dc2626;
  }
  .spark-sec-actions button.pre-on {
    background: #16a34a;
    color: #fff;
    border-color: #16a34a;
  }
  #sparkFlyMover {
    position: fixed;
    left: 50%;
    top: 48%;
    transform: translate3d(-50%, -50%, 0) scale(1);
    transform-origin: top left;
    z-index: 99990;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px;
    border-radius: 12px;
    background: #0f172a;
    color: #ffffff;
    font-weight: 800;
    font-size: 16px;
    pointer-events: none;
    transition: transform 0.75s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.3s ease 0.5s;
  }
</style>

<div id="sparkShopModalBg" aria-hidden="true">
  <div id="sparkShopCard">
    <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:1px solid #e5e7eb;margin-bottom:10px;">
      <div>
        <div style="font-size:16px;font-weight:800;color:#0f172a;">Coin Shop (55 Items)</div>
        <div id="sparkShopBalText" style="font-size:12.5px;font-weight:800;color:#b45309;">Available Coins: 0</div>
      </div>
      <button id="sparkShopClose" type="button" style="padding:6px 10px;border-radius:9px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-weight:800;cursor:pointer;">✕</button>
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
    <div id="sparkShopStatus" style="font-size:12px;font-weight:700;color:#15803d;margin-top:8px;min-height:18px;"></div>

    <div id="sparkAccBox" style="margin-top:12px;padding:11px;border-radius:12px;background:#fff;border:1px solid #cbd5e1;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <span style="font-size:12px;font-weight:800;color:#0f172a;">Profile &amp; 4-Digit PIN Sync</span>
        <button id="sparkAccLogoutBtn" type="button" style="display:none;padding:4px 8px;border-radius:7px;border:1px solid #cbd5e1;background:#f8fafc;color:#334155;font-size:11px;font-weight:700;cursor:pointer;">Logout</button>
      </div>
      <div id="sparkAccLoginView">
        <input id="sparkAccUserInp" type="text" class="spark-sec-input" placeholder="Username">
        <input id="sparkAccPinInp" type="password" inputmode="numeric" maxlength="4" class="spark-sec-input" placeholder="4-Digit Password">
        <div style="display:flex;gap:6px;">
          <button id="sparkAccLoginBtn" type="button" style="flex:1;padding:8px;border:none;border-radius:8px;background:#0f172a;color:#fff;font-size:12px;font-weight:700;cursor:pointer;">Login &amp; Restore</button>
          <button id="sparkAccCreateBtn" type="button" style="flex:1;padding:8px;border:none;border-radius:8px;background:#16a34a;color:#fff;font-size:12px;font-weight:700;cursor:pointer;">Create Account</button>
        </div>
        <input id="sparkAccPinConfirmInp" type="password" inputmode="numeric" maxlength="4" class="spark-sec-input" style="margin-top:6px;" placeholder="Confirm 4-Digit Password (for Create Account)">
      </div>
      <div id="sparkAccActiveView" style="display:none;font-size:12px;font-weight:700;color:#15803d;"></div>
      <div id="sparkAccMsg" style="font-size:11.5px;font-weight:700;margin-top:5px;min-height:14px;"></div>
    </div>
  </div>
</div>

<div id="sparkSecretModalBg" aria-hidden="true">
  <div id="sparkSecretCard">
    <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:1px solid #e5e7eb;margin-bottom:10px;">
      <div style="font-size:15.5px;font-weight:800;color:#0f172a;">Fast Attendance</div>
      <div style="display:flex;gap:6px;align-items:center;">
        <button id="sparkAttLogoutBtn" type="button" style="display:none;padding:5px 9px;border-radius:8px;border:1px solid #cbd5e1;background:#f8fafc;color:#334155;font-size:11.5px;font-weight:700;cursor:pointer;">Logout</button>
        <button id="sparkAttCloseBtn" type="button" style="padding:6px 10px;border-radius:9px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-weight:800;cursor:pointer;">✕</button>
      </div>
    </div>

    <div id="sparkAttAuthView">
      <div style="display:flex;gap:6px;margin-bottom:10px;">
        <button id="sparkAttTabLogin" type="button" style="flex:1;padding:7px;border-radius:8px;border:1px solid #0f172a;background:#0f172a;color:#fff;font-size:12px;font-weight:700;cursor:pointer;">Login</button>
        <button id="sparkAttTabReg" type="button" style="flex:1;padding:7px;border-radius:8px;border:1px solid #cbd5e1;background:#f1f5f9;color:#0f172a;font-size:12px;font-weight:700;cursor:pointer;">Register</button>
      </div>
      <input id="sparkAttNameInp" type="text" class="spark-sec-input" placeholder="Name">
      <input id="sparkAttPassInp" type="password" class="spark-sec-input" placeholder="Password">
      <button id="sparkAttSubmitBtn" type="button" style="width:100%;padding:9px;border:none;border-radius:9px;background:#0f172a;color:#fff;font-weight:700;cursor:pointer;">Continue</button>
      <div id="sparkAttAuthErr" style="color:#dc2626;font-size:12px;font-weight:700;margin-top:6px;min-height:16px;"></div>
    </div>

    <div id="sparkAttSheetView" style="display:none;">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
        <span id="sparkAttUserTag" style="font-size:12px;font-weight:800;color:#334155;"></span>
        <input id="sparkAttDateInp" type="date" style="padding:5px 8px;border:1px solid #cbd5e1;border-radius:8px;font-size:12px;">
      </div>
      <div id="sparkAttAddCustomBox" style="display:none;gap:6px;margin-bottom:8px;">
        <input id="sparkAttCustomStudentInp" type="text" placeholder="Add student name" style="flex:1;padding:7px 9px;border:1px solid #cbd5e1;border-radius:8px;font-size:12.5px;">
        <button id="sparkAttCustomStudentBtn" type="button" style="padding:7px 12px;border:none;border-radius:8px;background:#1d4ed8;color:#fff;font-weight:700;font-size:12px;cursor:pointer;">Add</button>
      </div>
      <div id="sparkAttRows"></div>
      <div style="display:flex;gap:8px;margin-top:10px;">
        <button id="sparkAttSaveBtn" type="button" style="flex:1;padding:9px;border:none;border-radius:10px;background:#0f172a;color:#fff;font-weight:700;cursor:pointer;">Save</button>
        <button id="sparkAttImgBtn" type="button" style="flex:1;padding:9px;border:none;border-radius:10px;background:#b91c1c;color:#fff;font-weight:700;cursor:pointer;">Save Image</button>
        <button id="sparkAttCopyBtn" type="button" style="flex:1;padding:9px;border:none;border-radius:10px;background:#15803d;color:#fff;font-weight:700;cursor:pointer;">Copy Absent</button>
      </div>
      <div id="sparkAttMsg" style="font-size:12px;font-weight:700;color:#15803d;margin-top:7px;min-height:16px;"></div>
    </div>
  </div>
</div>

<script>
(function(){
  if(window.__sparkUnifiedInit) return;
  window.__sparkUnifiedInit = true;

  var SHOP_KEY = "spark_em_unified_shop_v1";
  var ACC_MAP_KEY = "spark_em_unified_accs_v1";
  var ACTIVE_ACC_KEY = "spark_em_active_student_acc_v1";
  var ATT_USERS_KEY = "spark_em_sec_users_v1";
  var ATT_SESS_KEY = "spark_em_sec_session_v1";
  var ATT_DATA_KEY = "spark_em_sec_attendance_v1";
  var ATT_ROSTER_PREFIX = "spark_em_custom_roster_v1_";
  var JSONBIN_URL = "https://api.jsonbin.io/v3/b/6b141adf75de94618d454e0f";

  var FIXED_13 = [
    "Adarsh", "Sanketh", "Manish", "Keerthan", "Shashwath",
    "Sagar", "Rahil", "Vishwa", "Neeraj", "Shushanth",
    "Bhavish", "Divya", "Ajay Naik"
  ];

  var SHOP_55 = [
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

    ["ac_blue","Accents","Blue Spark",15,"#2563eb","Blue accent"],
    ["ac_gold","Accents","Gold Arc",25,"#d97706","Gold accent"],
    ["ac_crimson","Accents","Crimson Pulse",30,"#dc2626","Red accent"],
    ["ac_teal","Accents","Teal Wave",35,"#0d9488","Teal accent"],
    ["ac_violet","Accents","Violet Beam",45,"#7c3aed","Violet accent"],
    ["ac_lime","Accents","Lime Volt",60,"#65a30d","Lime accent"]
  ].map(function(r){ return { id:r[0], cat:r[1], name:r[2], price:r[3], color:r[4], desc:r[5] }; });

  function readJson(k, fb){
    try { return JSON.parse(localStorage.getItem(k) || JSON.stringify(fb)); }
    catch(e){ return fb; }
  }
  function writeJson(k, v){
    try { localStorage.setItem(k, JSON.stringify(v)); }
    catch(e){}
  }

  // --- COINS SINGLE SOURCE OF TRUTH ---
  function getXpCoinElements(){
    var out = [];
    var els = document.querySelectorAll("span, div, p, strong, b");
    for(var i = 0; i < els.length; i++){
      var el = els[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if(el.children && el.children.length > 0) continue;
      if(/^\d+\s*coins$/i.test((el.textContent || "").trim())){
        out.push(el);
      }
    }
    return out;
  }

  function readLiveCoins(){
    var nodes = getXpCoinElements();
    for(var i = 0; i < nodes.length; i++){
      var m = (nodes[i].textContent || "").trim().match(/^(\d+)\s*coins$/i);
      if(m) return Math.max(0, parseInt(m[1], 10));
    }
    var st = readJson(SHOP_KEY, null);
    if(st && typeof st.coins === "number") return Math.max(0, parseInt(st.coins, 10));
    return 0;
  }

  function setLiveCoinsEverywhere(val){
    var safe = Math.max(0, parseInt(val || 0, 10));
    var nodes = getXpCoinElements();
    for(var i = 0; i < nodes.length; i++){
      nodes[i].textContent = nodes[i].textContent.replace(/^\d+/, String(safe));
    }
    var st = getShopState();
    st.coins = safe;
    writeJson(SHOP_KEY, st);
    syncStudentAccountCloud();
  }

  function getShopState(){
    var st = readJson(SHOP_KEY, null);
    var domCoins = readLiveCoins();
    if(!st || typeof st !== "object"){
      st = { coins: domCoins, unlocked: ["th_cream"], equipped: { Themes: "th_cream" } };
    }
    st.unlocked = Array.isArray(st.unlocked) ? st.unlocked : ["th_cream"];
    st.equipped = (st.equipped && typeof st.equipped === "object") ? st.equipped : { Themes: "th_cream" };
    if(domCoins > Number(st.coins || 0) && st.unlocked.length <= 1){
      st.coins = domCoins;
    }
    st.coins = Math.max(0, parseInt(st.coins || 0, 10));
    return st;
  }

  // --- STUDENT 4-DIGIT PIN ACCOUNT SYNC ---
  function syncStudentAccountCloud(){
    var active = readJson(ACTIVE_ACC_KEY, null);
    if(!active || !active.username || !active.pin) return;
    var norm = active.username.trim().toLowerCase();
    var accs = readJson(ACC_MAP_KEY, {});
    accs[norm] = {
      username: active.username.trim(),
      pin: String(active.pin).trim(),
      shop: getShopState(),
      updatedAt: Date.now()
    };
    writeJson(ACC_MAP_KEY, accs);
    if(typeof fetch === "function"){
      fetch(JSONBIN_URL, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ spark_student_accounts: accs })
      }).catch(function(){});
    }
  }

  function renderTopBoxProfile(){
    var active = readJson(ACTIVE_ACC_KEY, null);
    var bar = document.getElementById("sparkTopProfileBar");
    var lbBtn = document.getElementById("sparkFastAttBtn");
    var host = (lbBtn && lbBtn.parentNode && lbBtn.parentNode.parentNode) ? lbBtn.parentNode.parentNode : null;

    if(!active || !active.username){
      if(bar && bar.parentNode) bar.parentNode.removeChild(bar);
      return;
    }
    if(!host) return;
    if(!bar){
      bar = document.createElement("div");
      bar.id = "sparkTopProfileBar";
      var sp = document.createElement("span");
      sp.id = "sparkTopProfileLabel";
      var btn = document.createElement("button");
      btn.id = "sparkTopProfileLogoutBtn";
      btn.type = "button";
      btn.textContent = "Logout";
      btn.onclick = function(){
        try { localStorage.removeItem(ACTIVE_ACC_KEY); } catch(e){}
        renderTopBoxProfile();
        refreshAccountBox();
      };
      bar.appendChild(sp);
      bar.appendChild(btn);
      host.appendChild(bar);
    }
    var lbl = document.getElementById("sparkTopProfileLabel");
    if(lbl) lbl.textContent = "Profile: " + active.username;
  }

  function refreshAccountBox(){
    var active = readJson(ACTIVE_ACC_KEY, null);
    var loginView = document.getElementById("sparkAccLoginView");
    var activeView = document.getElementById("sparkAccActiveView");
    var logoutBtn = document.getElementById("sparkAccLogoutBtn");
    if(active && active.username){
      if(loginView) loginView.style.display = "none";
      if(activeView){
        activeView.style.display = "block";
        activeView.textContent = "Synced Account: " + active.username + " (PIN Protected)";
      }
      if(logoutBtn) logoutBtn.style.display = "inline-block";
    } else {
      if(loginView) loginView.style.display = "block";
      if(activeView) activeView.style.display = "none";
      if(logoutBtn) logoutBtn.style.display = "none";
    }
  }

  // --- SHOP RENDER & BUY ---
  var currentShopCat = "All";

  function renderShopGrid(){
    var st = getShopState();
    var bal = document.getElementById("sparkShopBalText");
    if(bal) bal.textContent = "Available Coins: " + st.coins;

    var grid = document.getElementById("sparkShopGrid");
    if(!grid) return;
    grid.innerHTML = "";

    var filtered = SHOP_55.filter(function(it){
      return currentShopCat === "All" || it.cat === currentShopCat;
    });

    filtered.forEach(function(item){
      var isUnlocked = item.price === 0 || st.unlocked.indexOf(item.id) !== -1;
      var isEquipped = Boolean(st.equipped && st.equipped[item.cat] === item.id);

      var card = document.createElement("div");
      card.className = "spark-shop-item" + (isEquipped ? " equipped" : "");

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
      btn.className = "spark-shop-btn" + (isEquipped ? " equipped" : (isUnlocked ? " unlocked" : ""));
      btn.textContent = isEquipped ? "Equipped" : (isUnlocked ? "Equip" : ("Buy (" + item.price + " Coins)"));

      btn.onclick = function(){
        var cur = getShopState();
        var status = document.getElementById("sparkShopStatus");
        var unl = item.price === 0 || cur.unlocked.indexOf(item.id) !== -1;

        if(!unl){
          if(cur.coins < item.price){
            if(status){
              status.style.color = "#dc2626";
              status.textContent = "Need " + item.price + " coins (Available: " + cur.coins + ").";
            }
            return;
          }
          cur.coins = cur.coins - item.price;
          if(cur.unlocked.indexOf(item.id) === -1) cur.unlocked.push(item.id);
          cur.equipped[item.cat] = item.id;
          writeJson(SHOP_KEY, cur);
          setLiveCoinsEverywhere(cur.coins);
          if(status){
            status.style.color = "#15803d";
            status.textContent = "Bought & equipped " + item.name + "! Left: " + cur.coins + " coins.";
          }
          renderShopGrid();
          return;
        }

        cur.equipped[item.cat] = (cur.equipped[item.cat] === item.id && item.price > 0) ? "" : item.id;
        writeJson(SHOP_KEY, cur);
        if(status){
          status.style.color = "#15803d";
          status.textContent = item.name + (cur.equipped[item.cat] === item.id ? " equipped!" : " unequipped.");
        }
        renderShopGrid();
      };

      card.appendChild(sw);
      card.appendChild(nm);
      card.appendChild(ds);
      card.appendChild(btn);
      grid.appendChild(card);
    });
  }

  function openShop(){
    var bg = document.getElementById("sparkShopModalBg");
    if(!bg) return;
    var st = getShopState();
    var domCoins = readLiveCoins();
    if(domCoins > 0 && st.coins === 0 && st.unlocked.length <= 1){
      st.coins = domCoins;
      writeJson(SHOP_KEY, st);
    }
    var status = document.getElementById("sparkShopStatus");
    if(status) status.textContent = "";
    refreshAccountBox();
    renderShopGrid();
    bg.classList.add("open");
  }

  // --- FAST ATTENDANCE BESIDE LEADERBOARD ---
  var attMode = "login";
  var attDraft = {};
  var attDate = new Date().toISOString().slice(0, 10);

  function isDefaultShashikala(u){
    return String(u || "").trim().toLowerCase() === "shashikala";
  }

  function getAttRoster(u){
    if(isDefaultShashikala(u)) return FIXED_13.slice();
    var r = readJson(ATT_ROSTER_PREFIX + String(u || "").trim().toLowerCase(), []);
    return Array.isArray(r) ? r : [];
  }

  function renderAttSheet(u){
    var roster = getAttRoster(u);
    var customBox = document.getElementById("sparkAttAddCustomBox");
    if(customBox) customBox.style.display = isDefaultShashikala(u) ? "none" : "flex";

    var all = readJson(ATT_DATA_KEY + "_" + String(u).trim().toLowerCase(), {});
    var saved = all[attDate] || {};
    var next = {};
    roster.forEach(function(n){
      next[n] = (saved[n] === "Absent" || saved[n] === "Present") ? saved[n] : "";
    });
    attDraft = next;
    drawAttRows(u, roster);
  }

  function drawAttRows(u, roster){
    var box = document.getElementById("sparkAttRows");
    if(!box) return;
    box.innerHTML = "";
    if(!roster.length){
      box.innerHTML = '<div style="padding:10px;text-align:center;color:#64748b;font-size:12px;">Add students above to mark attendance.</div>';
      return;
    }
    roster.forEach(function(name, idx){
      var st = attDraft[name] || "";
      var row = document.createElement("div");
      row.className = "spark-sec-row" + (st === "Absent" ? " is-absent" : (st === "Present" ? " is-present" : ""));

      var left = document.createElement("div");
      left.innerHTML = '<div style="font-size:13px;font-weight:700;">' + (idx + 1) + '. ' + name + '</div><div style="font-size:11px;color:#64748b;">' + (st || "Blank") + '</div>';

      var acts = document.createElement("div");
      acts.className = "spark-sec-actions";

      var bAbs = document.createElement("button");
      bAbs.type = "button";
      bAbs.textContent = "Absent";
      if(st === "Absent") bAbs.className = "abs-on";
      bAbs.onclick = function(){
        attDraft[name] = (attDraft[name] === "Absent") ? "" : "Absent";
        drawAttRows(u, roster);
      };

      var bPre = document.createElement("button");
      bPre.type = "button";
      bPre.textContent = "Present";
      if(st === "Present") bPre.className = "pre-on";
      bPre.onclick = function(){
        attDraft[name] = (attDraft[name] === "Present") ? "" : "Present";
        drawAttRows(u, roster);
      };

      acts.appendChild(bAbs);
      acts.appendChild(bPre);

      if(!isDefaultShashikala(u)){
        var bDel = document.createElement("button");
        bDel.type = "button";
        bDel.textContent = "✕";
        bDel.onclick = function(){
          var nextR = roster.filter(function(_, i){ return i !== idx; });
          writeJson(ATT_ROSTER_PREFIX + String(u).trim().toLowerCase(), nextR);
          drawAttRows(u, nextR);
        };
        acts.appendChild(bDel);
      }

      row.appendChild(left);
      row.appendChild(acts);
      box.appendChild(row);
    });
  }

  function openFastAtt(){
    var bg = document.getElementById("sparkSecretModalBg");
    if(!bg) return;
    var sess = readJson(ATT_SESS_KEY, null);
    var authV = document.getElementById("sparkAttAuthView");
    var sheetV = document.getElementById("sparkAttSheetView");
    var outBtn = document.getElementById("sparkAttLogoutBtn");

    if(sess && sess.loggedIn && sess.name){
      if(authV) authV.style.display = "none";
      if(sheetV) sheetV.style.display = "block";
      if(outBtn) outBtn.style.display = "inline-block";
      var ut = document.getElementById("sparkAttUserTag");
      if(ut) ut.textContent = sess.name;
      attDate = new Date().toISOString().slice(0, 10);
      var di = document.getElementById("sparkAttDateInp");
      if(di){
        di.value = attDate;
        di.onchange = function(){ attDate = di.value || attDate; renderAttSheet(sess.name); };
      }
      renderAttSheet(sess.name);
    } else {
      if(authV) authV.style.display = "block";
      if(sheetV) sheetV.style.display = "none";
      if(outBtn) outBtn.style.display = "none";
    }
    bg.classList.add("open");
  }

  function placeFastAttBesideLeaderboard(){
    var oldBot = document.getElementById("sparkMamBtn");
    if(oldBot && oldBot.parentNode) oldBot.parentNode.removeChild(oldBot);
    if(document.getElementById("sparkFastAttBtn")) return;

    var btns = document.querySelectorAll("button, a, div[role='button']");
    var lb = null;
    for(var i = 0; i < btns.length; i++){
      if((btns[i].innerText || "").trim().toLowerCase().indexOf("leaderboard") !== -1){
        lb = btns[i];
        break;
      }
    }
    if(lb && lb.parentNode){
      var b = document.createElement("button");
      b.id = "sparkFastAttBtn";
      b.type = "button";
      b.textContent = "Fast Attendance";
      b.onclick = openFastAtt;
      lb.parentNode.style.display = "flex";
      lb.parentNode.style.flexWrap = "wrap";
      lb.parentNode.style.gap = "10px";
      lb.parentNode.insertBefore(b, lb.nextSibling);
    }
  }

  function removeFloatingProfileAndShuffleQuestions(){
    // Remove bottom Profile button
    var all = document.querySelectorAll("button, a, div[role='button']");
    for(var i = 0; i < all.length; i++){
      var el = all[i];
      if(!el || !el.closest) continue;
      if(el.closest("#sparkShopModalBg") || el.closest("#sparkSecretModalBg")) continue;
      if((el.innerText || "").trim() === "Profile"){
        el.style.setProperty("display", "none", "important");
      }
    }
  }

  // Shuffle questions helper & auto-shuffle on chapter start
  window.sparkShuffleArray = function(arr){
    if(!Array.isArray(arr)) return arr;
    var a = arr.slice();
    for(var i = a.length - 1; i > 0; i--){
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  };

  // Capture clicks for Theme Shop & Fast Attendance
  document.addEventListener("click", function(e){
    var t = e.target && e.target.closest ? e.target.closest("button, a, div[role='button']") : null;
    if(!t) return;
    if(t.closest("#sparkShopModalBg") || t.closest("#sparkSecretModalBg")) return;
    var txt = (t.innerText || "").trim().toLowerCase();
    if(txt.indexOf("theme shop") !== -1 || txt.indexOf("coin shop") !== -1){
      e.preventDefault();
      e.stopPropagation();
      if(e.stopImmediatePropagation) e.stopImmediatePropagation();
      openShop();
    } else if(txt.indexOf("chapter") !== -1 || txt.indexOf("start") !== -1){
      setTimeout(function(){
        var boxes = document.querySelectorAll("[class*='question-list' i], [class*='questions' i], [id*='questionList' i]");
        boxes.forEach(function(box){
          if(box.children && box.children.length >= 3 && box.dataset.sparkDone !== "1"){
            var ch = Array.prototype.slice.call(box.children);
            window.sparkShuffleArray(ch).forEach(function(c){ box.appendChild(c); });
            box.dataset.sparkDone = "1";
          }
        });
      }, 220);
    }
  }, true);

  document.addEventListener("DOMContentLoaded", function(){
    // Shop events
    var sc = document.getElementById("sparkShopClose");
    if(sc) sc.onclick = function(){ document.getElementById("sparkShopModalBg").classList.remove("open"); };

    var catBtns = document.querySelectorAll("#sparkShopCats button");
    catBtns.forEach(function(b){
      b.onclick = function(){
        catBtns.forEach(function(x){ x.classList.remove("active"); });
        b.classList.add("active");
        currentShopCat = b.getAttribute("data-cat") || "All";
        renderShopGrid();
      };
    });

    // Student 4-digit PIN account events
    var cBtn = document.getElementById("sparkAccCreateBtn");
    var lBtn = document.getElementById("sparkAccLoginBtn");
    var oBtn = document.getElementById("sparkAccLogoutBtn");
    var accMsg = document.getElementById("sparkAccMsg");

    if(cBtn) cBtn.onclick = function(){
      var u = (document.getElementById("sparkAccUserInp").value || "").trim();
      var p1 = (document.getElementById("sparkAccPinInp").value || "").trim();
      var p2 = (document.getElementById("sparkAccPinConfirmInp").value || "").trim();
      if(!u || !/^\d{4}$/.test(p1) || p1 !== p2){
        if(accMsg){ accMsg.style.color = "#dc2626"; accMsg.textContent = "Enter username & matching 4-digit PIN."; }
        return;
      }
      writeJson(ACTIVE_ACC_KEY, { username: u, pin: p1 });
      syncStudentAccountCloud();
      renderTopBoxProfile();
      refreshAccountBox();
      if(accMsg){ accMsg.style.color = "#15803d"; accMsg.textContent = "Account created & synced!"; }
    };

    if(lBtn) lBtn.onclick = function(){
      var u = (document.getElementById("sparkAccUserInp").value || "").trim();
      var p = (document.getElementById("sparkAccPinInp").value || "").trim();
      if(!u || !/^\d{4}$/.test(p)){
        if(accMsg){ accMsg.style.color = "#dc2626"; accMsg.textContent = "Enter username & 4-digit PIN."; }
        return;
      }
      var norm = u.toLowerCase();
      var localAccs = readJson(ACC_MAP_KEY, {});
      function finishAcc(obj){
        if(!obj || obj.pin !== p){
          if(accMsg){ accMsg.style.color = "#dc2626"; accMsg.textContent = "Wrong username or 4-digit PIN."; }
          return;
        }
        writeJson(ACTIVE_ACC_KEY, { username: obj.username || u, pin: p });
        if(obj.shop){
          writeJson(SHOP_KEY, obj.shop);
          if(typeof obj.shop.coins === "number") setLiveCoinsEverywhere(obj.shop.coins);
        }
        renderTopBoxProfile();
        refreshAccountBox();
        renderShopGrid();
        if(accMsg){ accMsg.style.color = "#15803d"; accMsg.textContent = "Logged in & restored!"; }
      }
      if(localAccs[norm]){ finishAcc(localAccs[norm]); return; }
      if(typeof fetch === "function"){
        fetch(JSONBIN_URL + "/latest").then(function(r){ return r.json(); }).then(function(d){
          var rec = d && d.record && d.record.spark_student_accounts && d.record.spark_student_accounts[norm];
          if(rec){
            var m = readJson(ACC_MAP_KEY, {}); m[norm] = rec; writeJson(ACC_MAP_KEY, m);
            finishAcc(rec);
          } else if(accMsg){
            accMsg.style.color = "#dc2626"; accMsg.textContent = "Account not found.";
          }
        }).catch(function(){});
      }
    };

    if(oBtn) oBtn.onclick = function(){
      try { localStorage.removeItem(ACTIVE_ACC_KEY); } catch(e){}
      renderTopBoxProfile();
      refreshAccountBox();
    };

    // Fast Attendance modal events
    var acClose = document.getElementById("sparkAttCloseBtn");
    if(acClose) acClose.onclick = function(){ document.getElementById("sparkSecretModalBg").classList.remove("open"); };

    var tabL = document.getElementById("sparkAttTabLogin");
    var tabR = document.getElementById("sparkAttTabReg");
    if(tabL) tabL.onclick = function(){ attMode = "login"; };
    if(tabR) tabR.onclick = function(){ attMode = "reg"; };

    var subBtn = document.getElementById("sparkAttSubmitBtn");
    if(subBtn) subBtn.onclick = function(){
      var n = (document.getElementById("sparkAttNameInp").value || "").trim();
      var p = (document.getElementById("sparkAttPassInp").value || "").trim();
      var err = document.getElementById("sparkAttAuthErr");
      if(!n || !p){ if(err) err.textContent = "Enter name and password."; return; }
      if(attMode === "reg"){
        var users = readJson(ATT_USERS_KEY, {});
        users[n.toLowerCase()] = { name: n, pass: p };
        writeJson(ATT_USERS_KEY, users);
        writeJson(ATT_SESS_KEY, { name: n, loggedIn: true });
        openFastAtt();
        return;
      }
      var ok = (n.toLowerCase() === "shashikala" && p === "0707");
      var uMap = readJson(ATT_USERS_KEY, {});
      if(!ok && uMap[n.toLowerCase()] && uMap[n.toLowerCase()].pass === p) ok = true;
      if(!ok){ if(err) err.textContent = "Invalid credentials."; return; }
      writeJson(ATT_SESS_KEY, { name: n, loggedIn: true });
      openFastAtt();
    };

    var attOut = document.getElementById("sparkAttLogoutBtn");
    if(attOut) attOut.onclick = function(){
      try { localStorage.removeItem(ATT_SESS_KEY); } catch(e){}
      openFastAtt();
    };

    var addCustBtn = document.getElementById("sparkAttCustomStudentBtn");
    if(addCustBtn) addCustBtn.onclick = function(){
      var s = readJson(ATT_SESS_KEY, null);
      var inp = document.getElementById("sparkAttCustomStudentInp");
      if(!s || !s.name || !inp) return;
      var val = (inp.value || "").trim();
      if(!val) return;
      var k = ATT_ROSTER_PREFIX + s.name.trim().toLowerCase();
      var r = readJson(k, []);
      if(r.indexOf(val) === -1){ r.push(val); writeJson(k, r); }
      inp.value = "";
      renderAttSheet(s.name);
    };

    var saveAttBtn = document.getElementById("sparkAttSaveBtn");
    if(saveAttBtn) saveAttBtn.onclick = function(){
      var s = readJson(ATT_SESS_KEY, null);
      if(!s || !s.name) return;
      var k = ATT_DATA_KEY + "_" + s.name.trim().toLowerCase();
      var all = readJson(k, {});
      all[attDate] = Object.assign({}, attDraft);
      writeJson(k, all);
      var m = document.getElementById("sparkAttMsg");
      if(m) m.textContent = "Saved";
    };

    var imgAttBtn = document.getElementById("sparkAttImgBtn");
    if(imgAttBtn) imgAttBtn.onclick = function(){
      var s = readJson(ATT_SESS_KEY, null);
      var u = (s && s.name) ? s.name : "";
      var abs = Object.keys(attDraft).filter(function(k){ return attDraft[k] === "Absent"; });
      var c = document.createElement("canvas");
      c.width = 900;
      c.height = Math.max(320, 220 + abs.length * 56);
      var ctx = c.getContext("2d");
      ctx.fillStyle = "#fcfbf8";
      ctx.fillRect(0, 0, c.width, c.height);
      ctx.fillStyle = "#0f172a";
      ctx.font = "bold 30px sans-serif";
      ctx.fillText("Absent (" + attDate + ") · " + u, 40, 65);
      ctx.font = "bold 24px sans-serif";
      ctx.fillStyle = "#b91c1c";
      if(!abs.length){
        ctx.fillText("None Absent", 40, 130);
      } else {
        abs.forEach(function(nm, idx){ ctx.fillText((idx + 1) + ". " + nm, 40, 130 + idx * 50); });
      }
      var a = document.createElement("a");
      a.download = "Absent_" + attDate + ".png";
      a.href = c.toDataURL("image/png");
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      var m = document.getElementById("sparkAttMsg");
      if(m) m.textContent = "Saved absent-only image";
    };

    var cpAttBtn = document.getElementById("sparkAttCopyBtn");
    if(cpAttBtn) cpAttBtn.onclick = function(){
      var abs = Object.keys(attDraft).filter(function(k){ return attDraft[k] === "Absent"; });
      var txt = "Absent (" + attDate + "):\n" + (abs.length ? abs.map(function(n, i){ return (i + 1) + ". " + n; }).join("\n") : "None");
      if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).catch(function(){});
      var m = document.getElementById("sparkAttMsg");
      if(m) m.textContent = "Absent list copied";
    };

    // SPARK EM fly to top header
    var mover = document.createElement("div");
    mover.id = "sparkFlyMover";
    mover.textContent = "⚡ SPARK EM";
    document.body.appendChild(mover);
    setTimeout(function(){
      mover.style.transform = "translate3d(-44vw, -43vh, 0) scale(0.75)";
    }, 650);
    setTimeout(function(){
      if(mover.parentNode) mover.parentNode.removeChild(mover);
    }, 1550);
  });

  setInterval(function(){
    placeFastAttBesideLeaderboard();
    removeFloatingProfileAndShuffleQuestions();
    renderTopBoxProfile();
    var st = getShopState();
    var bal = document.getElementById("sparkShopBalText");
    if(bal) bal.textContent = "Available Coins: " + st.coins;
  }, 800);
})();
</script>
<!-- SPARK_100_UNIFIED_APP_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", unified_100_block + "\n</body>", 1)
else:
    html = html + unified_100_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Full repo audit and 100% unified clean build for Coin Shop, coins sync, Fast Attendance, and profile" && git push')
print("\n=== 3. DONE! FULL AUDIT & 100% UNIFIED PUSH COMPLETE (v=", ver, ") ===")
