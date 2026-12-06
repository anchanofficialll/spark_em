import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove previous 120Hz / scroll-hijack blocks
for pat in [
    r'<!-- SPARK_120HZ_SMOOTH_START -->.*?<!-- SPARK_120HZ_SMOOTH_END -->',
    r'<!-- SPARK_NO_ZOOM_NATIVE_120HZ_START -->.*?<!-- SPARK_NO_ZOOM_NATIVE_120HZ_END -->',
]:
    html = re.sub(pat, '', html, flags=re.S)

# Lock viewport scale so accidental pinch/double-tap zoom never happens
viewport_tag = '<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">'
if re.search(r'<meta[^>]+name=["\']viewport["\'][^>]*>', html, flags=re.I):
    html = re.sub(r'<meta[^>]+name=["\']viewport["\'][^>]*>', viewport_tag, html, flags=re.I)
elif "<head>" in html:
    html = html.replace("<head>", "<head>\n  " + viewport_tag, 1)

clean_120hz = r"""
<!-- SPARK_NO_ZOOM_NATIVE_120HZ_START -->
<style id="sparkNoZoomNative120HzCss">
  html, body {
    margin: 0 !important;
    padding: 0 !important;
    width: 100% !important;
    max-width: 100vw !important;
    min-height: 100% !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
    -webkit-overflow-scrolling: touch !important;
    -webkit-text-size-adjust: 100% !important;
    text-size-adjust: 100% !important;
    touch-action: pan-y !important;
    overscroll-behavior-y: contain;
  }

  /* Pure native vertical pan on containers; no synthetic scrollBy jitter */
  div, section, main, article, aside, ul, ol, button, a {
    touch-action: pan-y !important;
    -webkit-tap-highlight-color: transparent;
  }
</style>

<script>
(function(){
  // Prevent accidental pinch zoom / multi-touch zoom without hijacking single-finger vertical scroll
  document.addEventListener("gesturestart", function(e){
    e.preventDefault();
  }, { passive: false });

  document.addEventListener("touchmove", function(e){
    if(e.touches && e.touches.length > 1){
      e.preventDefault();
    }
  }, { passive: false });

  var lastTap = 0;
  document.addEventListener("touchend", function(e){
    if(e.changedTouches && e.changedTouches.length === 1){
      var now = Date.now();
      if(now - lastTap < 260){
        // Allow normal button/input taps, block double-tap zoom
        var tag = (e.target && e.target.tagName || "").toLowerCase();
        if(tag !== "input" && tag !== "textarea" && tag !== "select"){
          e.preventDefault();
        }
      }
      lastTap = now;
    }
  }, { passive: false });
})();
</script>
<!-- SPARK_NO_ZOOM_NATIVE_120HZ_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", clean_120hz + "\n</body>", 1)
else:
    html = html + clean_120hz

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Disable accidental zoom and restore pure native vertical scrolling" && git push')
print("NO-ZOOM + NATIVE SCROLL PUSHED! v=", ver)
