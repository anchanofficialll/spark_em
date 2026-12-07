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

patterns = [
    r'<!-- SPARK_RIGHT_SFX_START -->.*?<!-- SPARK_RIGHT_SFX_END -->',
    r'<!-- SPARK_RIGHT_SFX_V2_START -->.*?<!-- SPARK_RIGHT_SFX_V2_END -->',
    r'<!-- SPARK_EXACT_MP3_SFX_START -->.*?<!-- SPARK_EXACT_MP3_SFX_END -->',
    r'<!-- SPARK_MP3_FIX_V3_START -->.*?<!-- SPARK_MP3_FIX_V3_END -->',
    r'<!-- SPARK_SINGLE_CLEAN_SFX_START -->.*?<!-- SPARK_SINGLE_CLEAN_SFX_END -->',
    r'<!-- SPARK_ONLY_USER_MP3S_START -->.*?<!-- SPARK_ONLY_USER_MP3S_END -->',
    r'<!-- SPARK_SHUFFLE_SINGLE_SFX_START -->.*?<!-- SPARK_SHUFFLE_SINGLE_SFX_END -->'
]
for pat in patterns:
    html = re.sub(pat, '', html, flags=re.S)

shuffle_block = f"""
<!-- SPARK_SHUFFLE_SINGLE_SFX_START -->
<script>
(function(){{
  if(window.__sparkShuffleSingleSfx) return;
  window.__sparkShuffleSingleSfx = true;

  var URI1 = "data:audio/mpeg;base64,{b64_1}";
  var URI2 = "data:audio/mpeg;base64,{b64_2}";

  var soundPool = [new Audio(URI1), new Audio(URI2)];
  soundPool[0].preload = "auto";
  soundPool[1].preload = "auto";
  soundPool[0].volume = 1.0;
  soundPool[1].volume = 1.0;

  var lastIdx = -1;
  var lockUntil = 0;
  var allowSparkPlay = false;
  var activeSparkAudio = null;

  // Mute any speechSynthesis ("Shabash" etc.)
  try {{
    if(window.speechSynthesis){{
      var origSpeak = window.speechSynthesis.speak ? window.speechSynthesis.speak.bind(window.speechSynthesis) : null;
      window.speechSynthesis.speak = function(utt){{
        var t = (utt && utt.text) ? String(utt.text).toLowerCase() : "";
        if(t.indexOf("shabash") !== -1 || t.indexOf("correct") !== -1 || t.indexOf("right") !== -1 || t.indexOf("wrong") !== -1){{
          return;
        }}
        if(origSpeak) return origSpeak(utt);
      }};
    }}
  }} catch(e){{}}

  // Intercept HTMLMediaElement.prototype.play so only our chosen shuffled MP3 plays
  try {{
    var origMediaPlay = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function(){{
      if(allowSparkPlay && (this === soundPool[0] || this === soundPool[1])){{
        return origMediaPlay.apply(this, arguments);
      }}
      if(Date.now() < lockUntil && this !== activeSparkAudio){{
        try {{ this.pause(); this.currentTime = 0; }} catch(e){{}}
        return Promise.resolve();
      }}
      return origMediaPlay.apply(this, arguments);
    }};
  }} catch(e){{}}

  function pickShuffledSound(){{
    var idx = Math.floor(Math.random() * soundPool.length);
    if(soundPool.length > 1 && idx === lastIdx){{
      idx = (idx + 1) % soundPool.length;
    }}
    lastIdx = idx;
    return soundPool[idx];
  }}

  function stopAllSounds(){{
    for(var i = 0; i < soundPool.length; i++){{
      try {{
        soundPool[i].pause();
        soundPool[i].currentTime = 0;
      }} catch(e){{}}
    }}
    var allAud = document.querySelectorAll("audio");
    for(var j = 0; j < allAud.length; j++){{
      try {{
        allAud[j].pause();
        allAud[j].currentTime = 0;
      }} catch(e){{}}
    }}
  }}

  function playShuffledOnce(){{
    var now = Date.now();
    if(now < lockUntil) return;
    lockUntil = now + 1800;

    stopAllSounds();
    var chosen = pickShuffledSound();
    activeSparkAudio = chosen;

    allowSparkPlay = true;
    try {{
      var p = chosen.play();
      if(p && p.catch) p.catch(function(){{}});
    }} catch(e){{}}
    setTimeout(function(){{
      allowSparkPlay = false;
    }}, 150);
  }}

  window.__sparkPlayRightAnswerSounds = playShuffledOnce;

  function isRightChoice(el){{
    if(!el) return false;
    var root = el.closest ? (el.closest("[class*='quiz' i], [class*='question' i], [class*='card' i], main, #root, #app") || document.body) : document.body;
    var txt = ((el.innerText || "") + " " + (root && root.innerText ? root.innerText.slice(-220) : "")).toLowerCase();
    var cls = ((el.className || "") + " " + (el.getAttribute && (el.getAttribute("data-correct") || el.getAttribute("data-result") || el.getAttribute("aria-label")) || "") + " " + (root && root.className ? root.className : "")).toLowerCase();

    if(cls.indexOf("wrong") !== -1 || cls.indexOf("incorrect") !== -1 || textBlobHasWrong(txt)) return false;

    if(
      cls.indexOf("correct") !== -1 ||
      cls.indexOf("right") !== -1 ||
      txt.indexOf("correct") !== -1 ||
      txt.indexOf("✓") !== -1 ||
      txt.indexOf("✔") !== -1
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

  function textBlobHasWrong(t){{
    return t.indexOf("wrong answer") !== -1 || t.indexOf("incorrect") !== -1;
  }}

  document.addEventListener("click", function(e){{
    var t = e.target;
    if(!t || !t.closest) return;
    if(t.closest("#sparkShopModalBg") || t.closest("#sparkSecretModalBg") || t.closest("#sparkEventModalBg")) return;

    var opt = t.closest("button, label, li, [role='button'], [class*='option' i], [class*='choice' i], [class*='answer' i]");
    if(!opt) return;

    var triggered = false;
    [100, 260, 480].forEach(function(ms){{
      setTimeout(function(){{
        if(triggered) return;
        if(isRightChoice(opt)){{
          triggered = true;
          playShuffledOnce();
        }}
      }}, ms);
    }});
  }}, true);
}})();
</script>
<!-- SPARK_SHUFFLE_SINGLE_SFX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", shuffle_block + "\n</body>", 1)
else:
    html = html + shuffle_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Shuffle single user MP3 per right answer and suppress duplicate/shabash audio" && git push')
print("SHUFFLED SINGLE SOUND PUSHED! v=", ver)
