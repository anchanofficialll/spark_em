import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_QUIZ_SCROLL_FIX_START -->.*?<!-- SPARK_QUIZ_SCROLL_FIX_END -->', '', html, flags=re.S)

fix_block = r"""
<!-- SPARK_QUIZ_SCROLL_FIX_START -->
<style id="sparkQuizScrollFixCss">
  html, body {
    background-color: #f6f3ee !important;
    width: 100% !important;
    max-width: 100vw !important;
    min-height: 100% !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
    -webkit-overflow-scrolling: touch !important;
    touch-action: pan-y pinch-zoom !important;
    margin: 0 !important;
    padding: 0 !important;
  }

  /* Ensure quiz/question containers allow normal vertical scrolling and fit cleanly */
  #app, .app, #root, main, .main, .container,
  [class*="quiz" i], [class*="question" i], [class*="exam" i], [class*="test" i], [class*="card" i] {
    max-width: 100% !important;
    box-sizing: border-box !important;
  }

  [class*="quiz" i], [class*="question" i], [class*="exam" i], [class*="test" i] {
    height: auto !important;
    max-height: none !important;
    overflow-x: hidden !important;
    overflow-y: visible !important;
    touch-action: pan-y pinch-zoom !important;
  }

  /* Make answer options wrap cleanly inside screen width */
  [class*="option" i], [class*="choice" i], [class*="answer" i] button, button[class*="opt" i] {
    max-width: 100% !important;
    width: 100% !important;
    white-space: normal !important;
    word-break: break-word !important;
    overflow-wrap: anywhere !important;
    touch-action: manipulation !important;
  }
</style>

<script>
(function(){
  function unlockQuizScroll(){
    var targets = document.querySelectorAll("body, main, section, div");
    targets.forEach(function(el){
      if(!el || el === document.documentElement) return;
      var st = window.getComputedStyle(el);
      if(st.overflowY === "hidden" && el.scrollHeight > el.clientHeight + 20){
        el.style.setProperty("overflow-y", "auto", "important");
        el.style.setProperty("-webkit-overflow-scrolling", "touch", "important");
      }
      if(st.overflowX === "scroll" || st.overflowX === "auto"){
        var cls = ((el.className || "") + " " + (el.id || "")).toLowerCase();
        if(cls.indexOf("quiz") !== -1 || cls.indexOf("question") !== -1 || cls.indexOf("main") !== -1){
          el.style.setProperty("overflow-x", "hidden", "important");
        }
      }
    });
  }

  unlockQuizScroll();
  setInterval(unlockQuizScroll, 1000);
})();
</script>
<!-- SPARK_QUIZ_SCROLL_FIX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", fix_block + "\n</body>", 1)
else:
    html = html + fix_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix vertical scroll and screen fit inside quiz answer view" && git push')
print("QUIZ SCROLL & FIT FIXED! v=", ver)
