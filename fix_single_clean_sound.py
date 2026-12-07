import base64, json, os, re, time

f1 = "chacha-phone-call.mp3"
f2 = "eh-funny-sound-ridlaboy.mp3"

if not os.path.exists(f1) or not os.path.exists(f2):
    print("Missing MP3s in ~/spark_em:", os.listdir("."))
    raise SystemExit(1)

with open(f1, "rb") as a1:
    b64_1 = base64.b64encode(a1.read()).decode("ascii")
with open(f2, "rb") as a2:
    b64_2 = base64.b64encode(a2.read()).decode("ascii")

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

# Wipe ALL old right-answer sound blocks so they never stack or overlap
patterns = [
    r'<!-- SPARK_RIGHT_SFX_START -->.*?<!-- SPARK_RIGHT_SFX_END -->',
    r'<!-- SPARK_RIGHT_SFX_V2_START -->.*?<!-- SPARK_RIGHT_SFX_V2_END -->',
    r'<!-- SPARK_EXACT_MP3_SFX_START -->.*?<!-- SPARK_EXACT_MP3_SFX_END -->',
    r'<!-- SPARK_MP3_FIX_V3_START -->.*?<!-- SPARK_MP3_FIX_V3_END -->',
    r'<!-- SPARK_SINGLE_CLEAN_SFX_START -->.*?<!-- SPARK_SINGLE_CLEAN_SFX_END -->'
]
for pat in patterns:
    html = re.sub(pat, '', html, flags=re.S)

single_block = f"""
<!-- SPARK_SINGLE_CLEAN_SFX_START -->
<script>
(function(){{
  if(window.__sparkSingleCleanSfx) return;
  window.__sparkSingleCleanSfx = true;

  var URI1 = "data:audio/mpeg;base64,{b64_1}";
  var URI2 = "data:audio/mpeg;base64,{b64_2}";

  var a1 = new Audio(URI1);
  var a2 = new Audio(URI2);
  a1.preload = "auto";
  a2.preload = "auto";
  a1.volume = 1.0;
  a2.volume = 1.0;

  var turn = 0;
  var lockUntil = 0;
  var lastTriggeredQuestionKey = "";

  function stopAllSparkAudio(){{
    try {{ a1.pause(); a1.currentTime = 0; }} catch(e){{}}
    try {{ a2.pause(); a2.currentTime = 0; }} catch(e){{}}
  }}

  function playOneCleanRightAudio(qKey){{
    var now = Date.now();
    if(now < lockUntil) return;
    if(qKey && qKey === lastTriggeredQuestionKey && (now - (lockUntil - 1200) < 2500)) return;

    lockUntil = now + 1200;
    lastTriggeredQuestionKey = qKey || "";

    stopAllSparkAudio();

    var chosen = (turn % 2 === 0) ? a1 : a2;
    turn++;

    try {{
      var p = chosen.play();
      if(p && p.catch) p.catch(function(){{}});
    }} catch(e){{}}
  }}

  window.__sparkPlayRightAnswerSounds = function(){{ playOneCleanRightAudio("manual_" + Date.now()); }};

  function isRightNow(el){{
    if(!el) return false;
    var root = el.closest ? (el.closest("[class*='quiz' i], [class*='question' i], [class*='card' i], main, #root, #app") || document.body) : document.body;
    var textBlob = ((el.innerText || "") + " " + (root && root.innerText ? root.innerText.slice(-220) : "")).toLowerCase();
    var clsBlob = ((el.className || "") + " " + (el.getAttribute && (el.getAttribute("data-correct") || el.getAttribute("data-result") || el.getAttribute("aria-label")) || "") + " " + (root && root.className ? root.className : "")).toLowerCase();

    if(clsBlob.indexOf("wrong") !== -1 || clsBlob.indexOf("incorrect") !== -1 || textBlob.indexOf("wrong answer") !== -1 || textBlob.indexOf("incorrect") !== -1){{
      return false;
    }}

    if(
      clsBlob.indexOf("correct") !== -1 ||
      clsBlob.indexOf("right") !== -1 ||
      textBlob.indexOf("correct") !== -1 ||
      textBlob.indexOf("✓") !== -1 ||
      textBlob.indexOf("✔") !== -1
    ){{
      return true;
    }}

    var nodes = root ? root.querySelectorAll("*") : [];
    for(var i = 0; i < Math.min(nodes.length, 100); i++){{
      var n = nodes[i];
      var c = (n.className || "").toString().toLowerCase();
      if(c.indexOf("correct") !== -1 || c.indexOf("right") !== -1) return true;
      var bg = (n.style && n.style.backgroundColor) ? n.style.backgroundColor.toLowerCase() : "";
      if(bg.indexOf("34, 197, 94") !== -1 || bg.indexOf("22, 163, 74") !== -1 || bg.indexOf("16, 185, 129") !== -1) return true;
    }}
    return false;
  }}

  document.addEventListener("click", function(e){{
    var t = e.target;
    if(!t || !t.closest) return;
    if(t.closest("#sparkShopModalBg") || t.closest("#sparkSecretModalBg") || t.closest("#sparkEventModalBg")) return;

    var opt = t.closest("button, label, li, [role='button'], [class*='option' i], [class*='choice' i], [class*='answer' i]");
    if(!opt) return;

    var root = opt.closest("[class*='question' i], [class*='quiz' i], [class*='card' i], main") || document.body;
    var qKey = (root && root.innerText ? root.innerText.slice(0, 70) : "") + "::" + (opt.innerText || "").slice(0, 30);

    var done = false;
    [120, 320].forEach(function(delay){{
      setTimeout(function(){{
        if(done) return;
        if(isRightNow(opt)){{
          done = true;
          playOneCleanRightAudio(qKey);
        }}
      }}, delay);
    }});
  }}, true);
}})();
</script>
<!-- SPARK_SINGLE_CLEAN_SFX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", single_block + "\n</body>", 1)
else:
    html = html + single_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove duplicate sound blocks and play only one clean MP3 per right answer" && git push')
print("SINGLE CLEAN SOUND PUSHED! v=", ver)
