import base64, json, os, re

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove previous cleaner if re-running
html = re.sub(r'<!-- HIDE_OLD_ADM_START -->.*?<!-- HIDE_OLD_ADM_END -->', '', html, flags=re.S)

cleaner = r"""
<!-- HIDE_OLD_ADM_START -->
<script>
(function(){
  function hideOldAdmin(){
    var els = document.querySelectorAll("button, a, [onclick], .btn, .nav-item, .tab, li, div, span");
    els.forEach(function(el){
      if(el.closest(".sp-dock, .sp-modal")) return;
      if(el.children.length > 2) return;
      var txt = (el.textContent || "").trim().toLowerCase();
      if(txt && txt.length <= 25 && (txt === "admin" || txt === "admin panel" || txt.indexOf("admin") !== -1)){
        el.style.setProperty("display", "none", "important");
      }
    });
  }
  hideOldAdmin();
  setTimeout(hideOldAdmin, 500);
  setTimeout(hideOldAdmin, 1500);
  new MutationObserver(hideOldAdmin).observe(document.body, {childList:true, subtree:true});
})();
</script>
<!-- HIDE_OLD_ADM_END -->
"""

html = html.replace("</body>", cleaner + "\n</body>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"window.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove old built-in admin option" && git push')
print("✅ OLD ADMIN OPTION REMOVED & PUSHED!")
