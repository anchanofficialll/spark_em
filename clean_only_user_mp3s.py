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
    r'<!-- SPARK_ONLY_USER_MP3S_START -->.*?<!-- SPARK_ONLY_USER_MP3S_END -->'
]
for pat in patterns:
    html = re.sub(pat, '', html, flags=re.S)

only_user_block = f"""
<!-- SPARK_ONLY_USER_MP3S_START -->
<script>
(function(){{
  if(window.__sparkOnlyUserMp3s) return;
  window.__sparkOnlyUserMp3s = true;

  var URI1 = "data:audio/mpeg;base64,{b64_1}";
  var URI2 = "data:audio/mpeg;base64,{b64_2}";

  var mp3A = new Audio(URI1);
  var mp3B = new Audio(URI2);
  mp3A.preload = "auto";
  mp3B.preload = "auto";
  mp3A.volume = 1.0;
  mp3B.volume = 1.0;

  // Block speechSynthesis ("Shabash beta" / TTS) if triggered on right answer
  try {{
    if(window.speechSynthesis && typeof window.speechSynthesis.speak === "function"){{
      var origSpeak = window.speechSynthesis.speak.bind(window.speechSynthesis);
      window.speechSynthesis.speak = function(utt){{
        var txt = (utt && utt.text) ? String(utt.text).toLowerCase() : "";
        if(txt.indexOf("shabash") !== -1 || txt.indexOf("correct") !== -1 || txt.indexOf("right") !== -1){{
          return;
        }}
        return origSpeak(utt);
      }};
    }}
  }} catch(e){{}}

  // Block any built-in audio elements except our own two MP3 audio objects
  var OrigAudio = window.Audio;
  var allowOwn = false;
  var playingOwnUntil = 0;

  window.Audio = function(src){{
    var el = new OrigAudio(src);
    if(!allowOwn && Date.now() < playingOwnUntil){{
      try {{
        el.muted = true;
        el.volume = 0;
        el.play = function(){{ return Promise.resolve(); }};
      }} catch(e){{}}
    }}
    return el;
  }};
  window.Audio.prototype = OrigAudio.prototype;

  var turn = 0;
  var lockUntil = 0;

  function playOnlyUserSound(){{
    var now = Date.now();
    if(now < lockUntil) return;
    lockUntil = now + 1100;
    playingOwnUntil = now + 1500;

    try {{ mp3A.pause(); mp3A.currentTime = 0; }} catch(e){{}}
    try {{ mp3B.pause(); mp3B.currentTime = 0; }} catch(e){{}}

    var chosen = (turn % 2 === 0) ? mp3A : mp3B;
    turn++;

    allowOwn = true;
    try {{
      var p = chosen.play();
      if(p && p.catch) p.catch(function(){{}});
    }} catch(e){{}}
    setTimeout(function(){{ allowOwn = false; }}, 120);
  }}

  window.__sparkPlayRightAnswerSounds = playOnlyUserSound;

  function isRightSelection(el){{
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

    var done = false;
    [120, 300].forEach(function(delay){{
      setTimeout(function(){{
        if(done) return;
        if(isRightSelection(opt)){{
          done = true;
          playOnlyUserSound();
        }}
      }}, delay);
    }});
  }}, true);
}})();
</script>
<!-- SPARK_ONLY_USER_MP3S_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", only_user_block + "\n</body>", 1)
else:
    html = html + only_user_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Play only user MP3s on right answer without duplicate or extra sounds" && git push')
print("ONLY USER MP3S PUSHED! v=", ver)
