import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_RIGHT_SFX_START -->.*?<!-- SPARK_RIGHT_SFX_END -->', '', html, flags=re.S)

right_sfx_block = r"""
<!-- SPARK_RIGHT_SFX_START -->
<script>
(function(){
  if(window.__sparkRightSfxInit) return;
  window.__sparkRightSfxInit = true;

  var SFX_KEY = "spark_em_right_sfx_enabled_v1";
  var lastPlayTime = 0;

  function isSfxEnabled(){
    var v = localStorage.getItem(SFX_KEY);
    return v === null ? true : (v === "1");
  }

  function playTone(ctx, freq, startOffset, duration, type, gainPeak){
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    osc.type = type || "sine";
    osc.frequency.setValueAtTime(freq, ctx.currentTime + startOffset);

    gain.gain.setValueAtTime(0.0001, ctx.currentTime + startOffset);
    gain.gain.exponentialRampToValueAtTime(gainPeak || 0.16, ctx.currentTime + startOffset + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + startOffset + duration);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start(ctx.currentTime + startOffset);
    osc.stop(ctx.currentTime + startOffset + duration + 0.02);
  }

  function playDualRightAnswerSounds(){
    if(!isSfxEnabled()) return;
    var now = Date.now();
    if(now - lastPlayTime < 350) return;
    lastPlayTime = now;

    try {
      var AudioCtx = window.AudioContext || window.webkitAudioContext;
      if(!AudioCtx) return;
      var ctx = new AudioCtx();
      if(ctx.state === "suspended" && ctx.resume){
        ctx.resume().catch(function(){});
      }

      // Sound 1 (First right-answer sound): Crisp ascending chime
      playTone(ctx, 587.33, 0.00, 0.14, "triangle", 0.16); // D5
      playTone(ctx, 880.00, 0.09, 0.18, "sine", 0.18);     // A5

      // Sound 2 (Second right-answer sound): Cheerful confirmation bell/chord
      playTone(ctx, 1046.50, 0.22, 0.20, "sine", 0.17);    // C6
      playTone(ctx, 1318.51, 0.30, 0.28, "triangle", 0.14); // E6
    } catch(e){}
  }

  window.__sparkPlayRightAnswerSounds = playDualRightAnswerSounds;

  // Detect right-answer selection in quiz UI
  document.addEventListener("click", function(e){
    var target = e.target;
    if(!target || !target.closest) return;
    if(target.closest("#sparkShopModalBg") || target.closest("#sparkSecretModalBg") || target.closest("#sparkEventModalBg")) return;

    var optionEl = target.closest("button, label, li, .option, [class*='option' i], [class*='choice' i], [class*='answer' i]");
    if(!optionEl) return;

    setTimeout(function(){
      var cls = (optionEl.className || "") + " " + (optionEl.getAttribute("data-correct") || "");
      var parentCls = (optionEl.parentElement && optionEl.parentElement.className) ? optionEl.parentElement.className : "";
      var combined = (cls + " " + parentCls).toLowerCase();

      var isRight =
        combined.indexOf("correct") !== -1 ||
        combined.indexOf("right") !== -1 ||
        combined.indexOf("success") !== -1 ||
        optionEl.getAttribute("aria-pressed") === "true" && combined.indexOf("wrong") === -1 && combined.indexOf("incorrect") === -1;

      // Also check if green/positive highlight appeared right after clicking an option
      if(!isRight && optionEl.style){
        var bg = (optionEl.style.backgroundColor || optionEl.style.borderColor || "").toLowerCase();
        if(bg.indexOf("green") !== -1 || bg.indexOf("34, 197, 94") !== -1 || bg.indexOf("22, 163, 74") !== -1 || bg.indexOf("16, 185, 129") !== -1){
          isRight = true;
        }
      }

      if(isRight){
        playDualRightAnswerSounds();
      }
    }, 60);
  }, true);
})();
</script>
<!-- SPARK_RIGHT_SFX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", right_sfx_block + "\n</body>", 1)
else:
    html = html + right_sfx_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add dual right-answer sound effects on correct quiz selection" && git push')
print("RIGHT ANSWER DUAL SOUNDS PUSHED! v=", ver)
