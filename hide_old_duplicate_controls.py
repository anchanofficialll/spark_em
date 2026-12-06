import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_HIDE_OLD_CONTROLS_START -->.*?<!-- SPARK_HIDE_OLD_CONTROLS_END -->', '', html, flags=re.S)

cleanup_hook = r"""
<!-- SPARK_HIDE_OLD_CONTROLS_START -->
<script>
(function(){
  function hideOldDuplicateControls(){
    var nodes = document.querySelectorAll("button, a, [role='button'], div, span, label");
    nodes.forEach(function(el){
      if(!el) return;
      // Keep our new 3-in-1 group, drawer, name modal, and teacher portal intact
      if(
        (el.closest && (
          el.closest(".sp-triple-group") ||
          el.closest("#n9ProfileDrawer") ||
          el.closest("#n9TeacherModal") ||
          el.closest("#n9NameModal")
        ))
      ) return;

      var txt = (el.innerText || el.textContent || "").trim().toLowerCase();
      var aria = ((el.getAttribute("aria-label") || "") + " " + (el.title || "") + " " + (el.id || "")).toLowerCase();

      // Match old standalone Sound / Light / Theme / Profile buttons or icon toggles
      var isOldSound = /^(sound|mute|unmute|audio|volume|🔊|🔇|🔈|🔉)$/.test(txt) || /\b(sound-btn|mute-btn|audio-toggle)\b/.test(aria);
      var isOldLight = /^(light|dark|theme|mode|☀|☀️|🌙|💡)$/.test(txt) || /\b(theme-btn|dark-mode|light-mode|theme-toggle)\b/.test(aria);
      var isOldProfile = /^(profile|my profile|👤)$/.test(txt) || /\b(profile-btn|user-profile-btn)\b/.test(aria);

      if((isOldSound || isOldLight || isOldProfile) && txt.length <= 16){
        el.style.setProperty("display", "none", "important");
      }
    });
  }

  hideOldDuplicateControls();
  setInterval(hideOldDuplicateControls, 800);
})();
</script>
<!-- SPARK_HIDE_OLD_CONTROLS_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", cleanup_hook + "\n</body>", 1)
else:
    html = html + cleanup_hook

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Hide old duplicate Light, Sound, and Profile buttons while keeping new 3-in-1 bar" && git push')
print("🧹 OLD DUPLICATE CONTROLS REMOVED! NEW 3-IN-1 BAR KEPT! v=", ver)
