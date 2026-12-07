import base64, json, os, re, time

f1 = "chacha-phone-call.mp3"
f2 = "eh-funny-sound-ridlaboy.mp3"

if not os.path.exists(f1) or not os.path.exists(f2):
    print("ERROR: MP3 files not found in ~/spark_em!")
    print("Found files:", [x for x in os.listdir(".") if x.endswith(".mp3")])
    raise SystemExit(1)

with open(f1, "rb") as a1:
    b64_1 = base64.b64encode(a1.read()).decode("ascii")
with open(f2, "rb") as a2:
    b64_2 = base64.b64encode(a2.read()).decode("ascii")

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_RIGHT_SFX_START -->.*?<!-- SPARK_RIGHT_SFX_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_RIGHT_SFX_V2_START -->.*?<!-- SPARK_RIGHT_SFX_V2_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_EXACT_MP3_SFX_START -->.*?<!-- SPARK_EXACT_MP3_SFX_END -->', '', html, flags=re.S)

mp3_block = f"""
<!-- SPARK_EXACT_MP3_SFX_START -->
<script>
(function(){{
  if(window.__sparkExactMp3Init) return;
  window.__sparkExactMp3Init = true;

  var DATA_URI_1 = "data:audio/mpeg;base64,{b64_1}";
  var DATA_URI_2 = "data:audio/mpeg;base64,{b64_2}";

  var aud1 = new Audio(DATA_URI_1);
  var aud2 = new Audio(DATA_URI_2);
  aud1.preload = "auto";
  aud2.preload = "auto";

  var toggleIdx = 0;
  var lastPlayedAt = 0;

  function playUserRightAnswerAudio(){{
    var now = Date.now();
    if(now - lastPlayedAt < 400) return;
    lastPlayedAt = now;

    try {{
      aud1.pause();
      aud2.pause();
      aud1.currentTime = 0;
      aud2.currentTime = 0;

      // Alternate between chacha-phone-call.mp3 and eh-funny-sound-ridlaboy.mp3 on each right answer
      var chosen = (toggleIdx % 2 === 0) ? aud1 : aud2;
      toggleIdx++;
      var p = chosen.play();
      if(p && p.catch) p.catch(function(){{}});
    }} catch(e){{}}
  }}

  window.__sparkPlayRightAnswerSounds = playUserRightAnswerAudio;

  function checkIfRightAnswer(el){{
    if(!el) return false;
    var box = el.closest ? (el.closest("[class*='question' i], [class*='quiz' i], [class*='card' i], main, body") || document.body) : document.body;
    var textBlob = ((el.innerText || "") + " " + (box && box.innerText ? box.innerText.slice(-180) : "")).toLowerCase();
    var attrBlob = ((el.className || "") + " " + (el.getAttribute && (el.getAttribute("data-correct") || el.getAttribute("data-result") || el.getAttribute("aria-label")) || "") + " " + (box && box.className ? box.className : "")).toLowerCase();

    if(attrBlob.indexOf("wrong") !== -1 || attrBlob.indexOf("incorrect") !== -1 || textBlob.indexOf("incorrect") !== -1 || textBlob.indexOf("wrong answer") !== -1){{
      return false;
    }}

    if(
      attrBlob.indexOf("correct") !== -1 ||
      attrBlob.indexOf("right") !== -1 ||
      textBlob.indexOf("correct!") !== -1 ||
      textBlob.indexOf("right answer") !== -1 ||
      textBlob.indexOf("✓") !== -1 ||
      textBlob.indexOf("✔") !== -1
    ){{
      return true;
    }}

    var cs = null;
    try {{ cs = window.getComputedStyle ? window.getComputedStyle(el) : null; }} catch(e){{}}
    var bg = ((el.style && el.style.backgroundColor) || (cs && cs.backgroundColor) || "").toLowerCase();
    if(bg.indexOf("34, 197, 94") !== -1 || bg.indexOf("22, 163, 74") !== -1 || bg.indexOf("16, 185, 129") !== -1 || bg.indexOf("74, 222, 128") !== -1){{
      return true;
    }}
    return false;
  }}

  document.addEventListener("pointerdown", function(e){{
    var t = e.target;
    if(!t || !t.closest) return;
    if(t.closest("#sparkShopModalBg") || t.closest("#sparkSecretModalBg") || t.closest("#sparkEventModalBg")) return;

    var opt = t.closest("button, label, li, [role='button'], [class*='option' i], [class*='choice' i], [class*='answer' i]");
    if(!opt) return;

    [0, 120, 280].forEach(function(ms){{
      setTimeout(function(){{
        if(checkIfRightAnswer(opt)){{
          playUserRightAnswerAudio();
        }}
      }}, ms);
    }});
  }}, true);
}})();
</script>
<!-- SPARK_EXACT_MP3_SFX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", mp3_block + "\n</body>", 1)
else:
    html = html + mp3_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({{json.dumps(b64)}});")

os.system('git add . && git commit -m "Embed exact user MP3 files for right-answer quiz audio" && git push')
print("EXACT USER MP3s EMBEDDED & PUSHED! v=", ver)
