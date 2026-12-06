import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_HOME_CHAPTER_SCROLL_START -->.*?<!-- SPARK_HOME_CHAPTER_SCROLL_END -->', '', html, flags=re.S)

home_scroll_block = r"""
<!-- SPARK_HOME_CHAPTER_SCROLL_START -->
<style id="sparkHomeChapterScrollCss">
  html, body {
    overflow-x: hidden !important;
    overflow-y: auto !important;
    height: auto !important;
    max-height: none !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
  }

  /* Unlock home screen and chapter/module/topic list containers so all chapters can be scrolled */
  [class*="home" i], [class*="chapter" i], [class*="module" i], [class*="topic" i],
  [class*="syllabus" i], [class*="unit" i], [class*="list" i], [class*="scroll" i] {
    max-height: none !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
  }
</style>

<script>
(function(){
  function unlockHomeChapters(){
    var all = document.querySelectorAll("div, section, main, ul, ol");
    all.forEach(function(el){
      if(!el || el === document.documentElement || el === document.body) return;
      var st = window.getComputedStyle(el);
      var idcls = ((el.id || "") + " " + (el.className || "")).toLowerCase();
      var looksLikeChapterArea = (
        idcls.indexOf("home") !== -1 ||
        idcls.indexOf("chapter") !== -1 ||
        idcls.indexOf("module") !== -1 ||
        idcls.indexOf("topic") !== -1 ||
        idcls.indexOf("list") !== -1 ||
        idcls.indexOf("main") !== -1 ||
        idcls.indexOf("app") !== -1
      );

      if(looksLikeChapterArea){
        if(st.overflowY === "hidden" || st.overflowY === "clip"){
          el.style.setProperty("overflow-y", "auto", "important");
        }
        if(st.overflowX === "scroll" || st.overflowX === "auto"){
          // Keep horizontal carousels only if intentional; otherwise avoid horizontal lock
        }
        if(st.maxHeight && st.maxHeight !== "none" && el.scrollHeight > el.clientHeight){
          el.style.setProperty("max-height", "none", "important");
        }
        el.style.setProperty("-webkit-overflow-scrolling", "touch", "important");
        el.style.setProperty("touch-action", "pan-y pinch-zoom", "important");
      }
    });

    // Also ensure document itself can scroll whenever page content is taller than viewport
    if(document.body && document.body.scrollHeight > window.innerHeight){
      document.documentElement.style.setProperty("overflow-y", "auto", "important");
      document.body.style.setProperty("overflow-y", "auto", "important");
    }
  }

  unlockHomeChapters();
  setInterval(unlockHomeChapters, 1000);
})();
</script>
<!-- SPARK_HOME_CHAPTER_SCROLL_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", home_scroll_block + "\n</body>", 1)
else:
    html = html + home_scroll_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Unlock Home page and chapter list vertical scrolling" && git push')
print("HOME CHAPTER SCROLL UNLOCKED! v=", ver)
