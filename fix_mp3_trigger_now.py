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

html = re.sub(r'<!-- SPARK_EXACT_MP3_SFX_START -->.*?<!-- SPARK_EXACT_MP3_SFX_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_MP3_FIX_V3_START -->.*?<!-- SPARK_MP3_FIX_V3_END -->', '', html, flags=re.S)

block = f"""
<!-- SPARK_MP3_FIX_V3_START -->
<script>
(function(){{
  if(window.__sparkMp3FixV3) return;
  window.__sparkMp3FixV3 = true;

  var URI1 = "data:audio/mpeg;base64,{b64_1}";
  var URI2 = "data:audio/mpeg;base64,{b64_2}";
  var idx = 0;
  var lastT = 0;

  function playBothOrAlternate(forceBoth){{
    var now = Date.now();
    if(!forceBoth && now - lastT < 450) return;
    lastT = now;

    try {{
      var a1 = new Audio(URI1);
      var a2 = new Audio(URI2);
      a1.volume = 1.0;
      a2.volume = 1.0;

      if(forceBoth){{
        var p1 = a1.play();
        if(p1 && p1.catch) p1.catch(function(){{}});
        setTimeout(function(){{
          var p2 = a2.play();
          if(p2 && p2.catch) p2.catch(function(){{}});
        }}, 700);
      }} else {{
        var chosen = (idx % 2 === 0) ? a1 : a2;
        idx++;
        var p = chosen.play();
        if(p && p.catch) p.catch(function(){{}});
      }}
    }} catch(e){{}}
  }}

  window.__sparkPlayRightAnswerSounds = function(){{ playBothOrAlternate(false); }};

  function hasRightFeedback(el){{
    if(!el) return false;
    var root = el.closest ? (el.closest("[class*='quiz' i], [class*='question' i], [class*='card' i], main, #root, #app") || document.body) : document.body;
    var txt = ((el.innerText || "") + " " + (root && root.innerText ? root.innerText : "")).toLowerCase();
    var cls = ((el.className || "") + " " + (root && root.className ? root.className : "")).toLowerCase();

    if(cls.indexOf("wrong") !== -1 || cls.indexOf("incorrect") !== -1 || txt.indexOf("wrong answer") !== -1 || txt.indexOf("incorrect") !== -1){{
      return false;
    }}

    if(
      cls.indexOf("correct") !== -1 ||
      cls.indexOf("right") !== -1 ||
      cls.indexOf("success") !== -1 ||
      txt.indexOf("correct") !== -1 ||
      txt.indexOf("✓") !== -1 ||
      txt.indexOf("✔") !== -1
    ){{
      return true;
    }}

    var all = root ? root.querySelectorAll("*") : [];
    for(var i = 0; i < Math.min(all.length, 120); i++){{
      var n = all[i];
      var c = (n.className || "").toString().toLowerCase();
      if(c.indexOf("correct") !== -1 || c.indexOf("right") !== -1){{
        return true;
      }}
      var bg = (n.style && n.style.backgroundColor) ? n.style.backgroundColor.toLowerCase() : "";
      if(bg.indexOf("34, 197, 94") !== -1 || bg.indexOf("22, 163, 74") !== -1 || bg.indexOf("16, 185, 129") !== -1){{
        return true;
      }}
    }}
    return false;
  }}

  document.addEventListener("click", function(e){{
    var t = e.target;
    if(!t || !t.closest) return;
    if(t.closest("#sparkShopModalBg") || t.closest("#sparkSecretModalBg") || t.closest("#sparkEventModalBg")) return;

    var btn = t.closest("button, label, li, [role='button'], [class*='option' i], [class*='choice' i], [class*='answer' i]");
    if(!btn) return;

    [80, 220, 450].forEach(function(delay){{
      setTimeout(function(){{
        if(hasRightFeedback(btn)){{
          playBothOrAlternate(false);
        }}
      }}, delay);
    }});
  }}, true);

  function addQuickMp3TestBtn(){{
    if(document.getElementById("sparkMp3TestBtn")) return;
    var anchor = document.getElementById("sparkEventsOpenBtn") || document.getElementById("sparkFastAttBtn");
    if(!anchor || !anchor.parentNode) return;

    var b = document.createElement("button");
    b.id = "sparkMp3TestBtn";
    b.type = "button";
    b.textContent = "🔊 Test MP3";
    b.style.cssText = "padding:9px 12px;border-radius:12px;font-size:12.5px;font-weight:800;cursor:pointer;border:1px solid #22c55e;background:#14532d;color:#dcfce7;";
    b.onclick = function(){{
      playBothOrAlternate(true);
    }};
    anchor.parentNode.insertBefore(b, anchor.nextSibling);
  }}

  setInterval(addQuickMp3TestBtn, 1000);
}})();
</script>
<!-- SPARK_MP3_FIX_V3_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", block + "\n</body>", 1)
else:
    html = html + block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix right-answer MP3 trigger and add direct Test MP3 button" && git push')
print("MP3 FIX V3 PUSHED! v=", ver)
