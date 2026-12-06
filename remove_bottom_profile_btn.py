import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_REMOVE_PROFILE_BTN_START -->.*?<!-- SPARK_REMOVE_PROFILE_BTN_END -->', '', html, flags=re.S)

remove_profile_block = r"""
<!-- SPARK_REMOVE_PROFILE_BTN_START -->
<script>
(function(){
  function purgeFloatingProfileButton(){
    var els = document.querySelectorAll("button, a, div[role='button'], span");
    for(var i = 0; i < els.length; i++){
      var el = els[i];
      if(!el || !el.parentNode) continue;
      if(el.closest && (el.closest("#sparkSecretModalBg") || el.closest("#sparkShopModalBg"))){
        continue;
      }
      var txt = (el.innerText || el.textContent || "").trim();
      if(txt === "Profile" || /^👤\s*Profile$/i.test(txt)){
        var st = window.getComputedStyle(el);
        if(st.position === "fixed" || st.position === "sticky" || el.tagName === "BUTTON" || el.tagName === "A"){
          el.style.setProperty("display", "none", "important");
          el.style.setProperty("visibility", "hidden", "important");
          el.style.setProperty("pointer-events", "none", "important");
          if(el.parentNode && el.parentNode.tagName === "BODY"){
            el.parentNode.removeChild(el);
          }
        }
      }
    }
  }

  purgeFloatingProfileButton();
  setTimeout(purgeFloatingProfileButton, 250);
  setTimeout(purgeFloatingProfileButton, 900);
  setInterval(purgeFloatingProfileButton, 1500);
})();
</script>
<!-- SPARK_REMOVE_PROFILE_BTN_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", remove_profile_block + "\n</body>", 1)
else:
    html = html + remove_profile_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove unused bottom floating Profile button" && git push')
print("BOTTOM PROFILE BUTTON REMOVED & PUSHED! v=", ver)
