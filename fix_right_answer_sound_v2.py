import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_RIGHT_SFX_START -->.*?<!-- SPARK_RIGHT_SFX_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_RIGHT_SFX_V2_START -->.*?<!-- SPARK_RIGHT_SFX_V2_END -->', '', html, flags=re.S)

sfx_v2_block = r"""
<!-- SPARK_RIGHT_SFX_V2_START -->
<script>
(function(){
  if(window.__sparkRightSfxV2) return;
  window.__sparkRightSfxV2 = true;

  var sharedCtx = null;
  var lastSoundAt = 0;

  function ensureAudioContext(){
    try {
      var Ctx = window.AudioContext || window.webkitAudioContext;
      if(!Ctx) return null;
      if(!sharedCtx || sharedCtx.state === "closed"){
        sharedCtx = new Ctx();
      }
      if(sharedCtx.state === "suspended" && sharedCtx.resume){
        sharedCtx.resume().catch(function(){});
      }
      return sharedCtx;
    } catch(e){
      return null;
    }
  }

  function tone(ctx, freq, delay, dur, kind, vol){
    var o = ctx.createOscillator();
    var g = ctx.createGain();
    o.type = kind || "sine";
    o.frequency.setValueAtTime(freq, ctx.currentTime + delay);

    g.gain.setValueAtTime(0.0001, ctx.currentTime + delay);
    g.gain.exponentialRampToValueAtTime(vol || 0.2, ctx.currentTime + delay + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + delay + dur);

    o.connect(g);
    g.connect(ctx.destination);
    o.start(ctx.currentTime + delay);
    o.stop(ctx.currentTime + delay + dur + 0.02);
  }

  function playTwoRightSounds(){
    var now = Date.now();
    if(now - lastSoundAt < 280) return;
    lastSoundAt = now;

    var ctx = ensureAudioContext();
    if(!ctx) return;

    // Sound 1: Crisp double-chime right answer sound
    tone(ctx, 659.25, 0.00, 0.14, "triangle", 0.22); // E5
    tone(ctx, 987.77, 0.09, 0.18, "sine", 0.24);     // B5

    // Sound 2: Bright celebratory chord right answer sound
    tone(ctx, 1046.50, 0.23, 0.18, "sine", 0.22);    // C6
    tone(ctx, 1318.51, 0.31, 0.26, "triangle", 0.20); // E6
  }

  window.__sparkPlayRightAnswerSounds = playTwoRightSounds;

  function checkCorrectState(el){
    if(!el) return false;
    var box = el.closest ? (el.closest("[class*='question' i], [class*='quiz' i], [class*='card' i], main, body") || document.body) : document.body;
    var textBlob = ((el.innerText || "") + " " + (box && box.innerText ? box.innerText.slice(-180) : "")).toLowerCase();
    var attrBlob = ((el.className || "") + " " + (el.getAttribute && (el.getAttribute("data-correct") || el.getAttribute("data-result") || el.getAttribute("aria-label")) || "") + " " + (box && box.className ? box.className : "")).toLowerCase();

    var hasWrong = attrBlob.indexOf("wrong") !== -1 || attrBlob.indexOf("incorrect") !== -1 || textBlob.indexOf("incorrect") !== -1 || textBlob.indexOf("wrong answer") !== -1;
    if(hasWrong) return false;

    if(
      attrBlob.indexOf("correct") !== -1 ||
      attrBlob.indexOf("right") !== -1 ||
      textBlob.indexOf("correct!") !== -1 ||
      textBlob.indexOf("right answer") !== -1 ||
      textBlob.indexOf("✓") !== -1 ||
      textBlob.indexOf("✔") !== -1
    ){
      return true;
    }

    var cs = null;
    try { cs = window.getComputedStyle ? window.getComputedStyle(el) : null; } catch(e){}
    var bg = ((el.style && el.style.backgroundColor) || (cs && cs.backgroundColor) || "").toLowerCase();
    if(bg.indexOf("34, 197, 94") !== -1 || bg.indexOf("22, 163, 74") !== -1 || bg.indexOf("16, 185, 129") !== -1 || bg.indexOf("74, 222, 128") !== -1){
      return true;
    }
    return false;
  }

  document.addEventListener("pointerdown", function(e){
    ensureAudioContext();
    var t = e.target;
    if(!t || !t.closest) return;
    if(t.closest("#sparkShopModalBg") || t.closest("#sparkSecretModalBg") || t.closest("#sparkEventModalBg")) return;

    var opt = t.closest("button, label, li, [role='button'], [class*='option' i], [class*='choice' i], [class*='answer' i]");
    if(!opt) return;

    [0, 120, 280].forEach(function(ms){
      setTimeout(function(){
        if(checkCorrectState(opt)){
          playTwoRightSounds();
        }
      }, ms);
    });
  }, true);

  function addSoundTestButton(){
    var card = document.getElementById("sparkEventCard");
    if(!card || document.getElementById("sparkTestRightSfxBtn")) return;
    var btn = document.createElement("button");
    btn.id = "sparkTestRightSfxBtn";
    btn.type = "button";
    btn.className = "spark-ev-btn";
    btn.style.marginBottom = "10px";
    btn.textContent = "🔊 Test Right Answer Sound (2x)";
    btn.onclick = function(){
      playTwoRightSounds();
      var m = document.getElementById("sparkEvMsg");
      if(m) m.textContent = "Playing right-answer sounds...";
    };
    var msgEl = document.getElementById("sparkEvMsg");
    if(msgEl && msgEl.parentNode === card){
      card.insertBefore(btn, msgEl);
    } else {
      card.appendChild(btn);
    }
  }

  setInterval(addSoundTestButton, 1000);
})();
</script>
<!-- SPARK_RIGHT_SFX_V2_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", sfx_v2_block + "\n</body>", 1)
else:
    html = html + sfx_v2_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix right-answer dual sound trigger and add sound test button in Events" && git push')
print("RIGHT ANSWER SOUND V2 PUSHED! v=", ver)
