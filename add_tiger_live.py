import base64, glob, json, os, re, time

# Try finding tiger image in common Termux/Android paths if placed there
tiger_b64 = ""
candidates = [
    "tiger.png", "tiger.jpg", "tiger.webp",
    "/sdcard/Download/tiger.png", "/sdcard/Download/tiger.jpg",
    "/sdcard/Pictures/tiger.png", "/sdcard/Pictures/tiger.jpg"
] + glob.glob("/sdcard/Download/*tiger*") + glob.glob("/sdcard/Pictures/*tiger*")

for p in candidates:
    if os.path.isfile(p):
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else ("image/webp" if ext == "webp" else "image/png")
        raw_bytes = open(p, "rb").read()
        tiger_b64 = f"data:{mime};base64," + base64.b64encode(raw_bytes).decode("ascii")
        print("✅ Loaded tiger image from:", p)
        break

if not tiger_b64:
    # Crisp tiger emblem fallback if image file is not in /sdcard
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
      <circle cx="60" cy="60" r="56" fill="#fff7ed" stroke="#ea580c" stroke-width="4"/>
      <path d="M22 68 C32 42, 62 34, 88 46 L98 34 L96 54 C104 62, 102 74, 90 78 L72 74 L44 86 L26 80 Z" fill="#f97316" stroke="#1e293b" stroke-width="3" stroke-linejoin="round"/>
      <path d="M44 46 L48 58 M58 42 L61 56 M72 44 L73 56 M54 72 L58 82" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="84" cy="54" r="3" fill="#1e293b"/>
    </svg>'''
    tiger_b64 = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
    print("ℹ️ Using built-in tiger emblem (place tiger.jpg in /sdcard/Download/ to use exact photo)")

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- TIGER_BADGE_START -->.*?<!-- TIGER_BADGE_END -->', '', html, flags=re.S)

tiger_patch = f"""
<!-- TIGER_BADGE_START -->
<style>
  .sp-tiger-chip {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: linear-gradient(135deg, #fff7ed, #ffedd5);
    border: 1.5px solid #fb923c;
    border-radius: 999px;
    padding: 5px 12px 5px 6px;
    box-shadow: 0 4px 12px rgba(234, 88, 12, 0.2);
    cursor: pointer;
    user-select: none;
  }}
  .sp-tiger-chip img {{
    width: 34px;
    height: 34px;
    object-fit: contain;
    border-radius: 50%;
    background: #ffffff;
    padding: 2px;
  }}
  .sp-tiger-chip span {{
    font-size: 12px;
    font-weight: 800;
    color: #9a3412;
  }}
  .sp-tiger-float {{
    position: fixed;
    left: 14px;
    bottom: 16px;
    z-index: 9990;
    width: 46px;
    height: 46px;
    border-radius: 50%;
    border: 2px solid #fb923c;
    background: #ffffff;
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    overflow: hidden;
    padding: 3px;
  }}
  .sp-tiger-float img {{
    width: 100%;
    height: 100%;
    object-fit: contain;
  }}
</style>

<button class="sp-tiger-float" title="Tiger Mascot" onclick="sparkTigerTap()">
  <img src="{tiger_b64}" alt="Tiger">
</button>

<script>
(function(){{
  function injectTigerInProfile(){{
    var nameDisp = document.getElementById("profNameDisp");
    if(!nameDisp) return;
    var parentCard = nameDisp.parentElement;
    if(!parentCard || parentCard.querySelector(".sp-tiger-chip")) return;
    var chip = document.createElement("div");
    chip.className = "sp-tiger-chip";
    chip.style.margin = "8px auto 4px";
    chip.innerHTML = '<img src="{tiger_b64}" alt="Tiger"><span>SPARK Tiger</span>';
    chip.onclick = function(){{ if(window.sparkTigerTap) window.sparkTigerTap(); }};
    nameDisp.insertAdjacentElement("afterend", chip);
  }}

  window.sparkTigerTap = function(){{
    try{{
      var AC = window.AudioContext || window.webkitAudioContext;
      if(AC){{
        var ctx = new AC();
        var osc = ctx.createOscillator();
        var gain = ctx.createGain();
        osc.type = "triangle";
        osc.frequency.setValueAtTime(220, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(110, ctx.currentTime + 0.25);
        gain.gain.setValueAtTime(0.12, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.3);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.stop(ctx.currentTime + 0.31);
      }}
    }}catch(e){{}}
  }};

  injectTigerInProfile();
  setInterval(injectTigerInProfile, 800);
}})();
</script>
<!-- TIGER_BADGE_END -->
"""

html = html.replace("</body>", tiger_patch + "\n</body>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add live Tiger badge without APK rebuild" && git push')
print("🐅 TIGER ADDED LIVE WITHOUT REBUILD! v=", ver)
