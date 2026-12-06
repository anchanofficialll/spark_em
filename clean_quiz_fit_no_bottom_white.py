import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Remove any "SPARK TIGER" text occurrences (case-insensitive)
html = re.sub(r'spark\s*tiger', '', html, flags=re.I)

# Remove previous quiz-fit block if re-running
html = re.sub(r'<!-- SPARK_QUIZ_FIT_NO_WHITE_START -->.*?<!-- SPARK_QUIZ_FIT_NO_WHITE_END -->', '', html, flags=re.S)

quiz_fit_css = r"""
<!-- SPARK_QUIZ_FIT_NO_WHITE_START -->
<style id="sparkQuizFitNoWhiteCss">
  html, body {
    background-color: #f6f3ee !important;
    min-height: 100vh !important;
    max-width: 100vw !important;
    overflow-x: hidden !important;
    margin: 0 !important;
    padding-bottom: 0 !important;
  }

  /* Prevent white bottom bands/strips at the bottom of the screen */
  body::after, html::after {
    content: none !important;
    display: none !important;
  }

  /* Keep question & answer containers cleanly fitted inside mobile width */
  .container, .main, .app, .quiz-container, .quiz-box, .question-box, .options-list, .option-btn {
    max-width: 100% !important;
    box-sizing: border-box !important;
  }

  .option-btn, button[class*="option" i], .choice, .answer-option {
    width: 100% !important;
    text-align: left !important;
    word-break: break-word !important;
    overflow-wrap: anywhere !important;
    margin-bottom: 8px !important;
  }
</style>

<script>
(function(){
  function stripSparkTigerAndWhiteBottom(){
    // Remove "SPARK TIGER" from visible text nodes if any remain
    var walker = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT, null, false);
    var node;
    while((node = walker.nextNode())){
      if(node.nodeValue && /spark\s*tiger/i.test(node.nodeValue)){
        node.nodeValue = node.nodeValue.replace(/spark\s*tiger/gi, "").trim();
      }
    }

    // Hide pure white full-width bottom strips/bars
    document.querySelectorAll("div, section, footer").forEach(function(el){
      if(!el || el === document.body) return;
      var st = window.getComputedStyle(el);
      var rect = el.getBoundingClientRect();
      var bg = (st.backgroundColor || "").replace(/\s+/g, "");
      var isWhite = (bg === "rgb(255,255,255)" || bg === "#fff" || bg === "#ffffff");
      var isBottomStrip = rect.width >= window.innerWidth * 0.9 && rect.top >= window.innerHeight * 0.78 && rect.height <= 140;
      var hasText = (el.innerText || "").trim().length > 0;
      if(isWhite && isBottomStrip && !hasText){
        el.style.setProperty("display", "none", "important");
      }
    });
  }

  stripSparkTigerAndWhiteBottom();
  setInterval(stripSparkTigerAndWhiteBottom, 1200);
})();
</script>
<!-- SPARK_QUIZ_FIT_NO_WHITE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", quiz_fit_css + "\n</body>", 1)
else:
    html = html + quiz_fit_css

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove SPARK TIGER text, fit answer screen cleanly, and remove bottom white strip" && git push')
print("DONE! SPARK TIGER REMOVED, QUIZ FIT CLEAN & NO BOTTOM WHITE! v=", ver)
