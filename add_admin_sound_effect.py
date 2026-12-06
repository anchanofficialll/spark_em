import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_ADMIN_SFX_START -->.*?<!-- SPARK_ADMIN_SFX_END -->', '', html, flags=re.S)

admin_sfx = r"""
<!-- SPARK_ADMIN_SFX_START -->
<script>
(function(){
  var audioCtx = null;

  function ensureAudioCtx(){
    var Ctx = window.AudioContext || window.webkitAudioContext;
    if(!Ctx) return null;
    if(!audioCtx){
      audioCtx = new Ctx();
    }
    if(audioCtx.state === "suspended" && audioCtx.resume){
      audioCtx.resume().catch(function(){});
    }
    return audioCtx;
  }

  // Distinct crisp tone for Admin actions (different from standard student click/answer tones)
  window.sparkPlayAdminSound = function(type){
    try{
      var ctx = ensureAudioCtx();
      if(!ctx) return;
      var now = ctx.currentTime;
      var notes = (type === "denied") ? [310, 210] : [587.33, 880, 1174.66]; // D5 -> A5 -> D6 chime
      notes.forEach(function(freq, idx){
        var osc = ctx.createOscillator();
        var gain = ctx.createGain();
        osc.type = (type === "denied") ? "sawtooth" : "triangle";
        osc.frequency.setValueAtTime(freq, now + idx * 0.065);

        gain.gain.setValueAtTime(0.001, now + idx * 0.065);
        gain.gain.exponentialRampToValueAtTime(0.14, now + idx * 0.065 + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.0008, now + idx * 0.065 + 0.16);

        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now + idx * 0.065);
        osc.stop(now + idx * 0.065 + 0.17);
      });
    }catch(e){}
  };

  function isAdminElement(el){
    if(!el) return false;
    var bag = (
      (el.id || "") + " " +
      (el.className || "") + " " +
      (el.getAttribute && (el.getAttribute("data-role") || el.getAttribute("aria-label") || "")) + " " +
      (el.textContent || "")
    ).toLowerCase();
    if(bag.length > 220) bag = bag.slice(0, 220);
    return /\b(admin|@adm\s*sanketh|0707)\b/.test(bag);
  }

  document.addEventListener("click", function(e){
    var t = e.target;
    if(!t) return;
    var target = t.closest("button, a, [role='button'], div, span, li") || t;
    if(isAdminElement(target)){
      window.sparkPlayAdminSound("grant");
    }
  }, true);

  document.addEventListener("input", function(e){
    var inp = e.target;
    if(!inp || inp.tagName !== "INPUT") return;
    var val = (inp.value || "").trim().toLowerCase();
    if(val === "0707" || val === "@adm sanketh" || val === "admin"){
      window.sparkPlayAdminSound("grant");
    }
  }, true);
})();
</script>
<!-- SPARK_ADMIN_SFX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", admin_sfx + "\n</body>", 1)
else:
    html = html + admin_sfx

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Web Audio sound effect for admin actions" && git push')
print("🔊 ADMIN SOUND EFFECT LIVE PUSHED! v=", ver)
