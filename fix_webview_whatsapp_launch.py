import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_DIRECT_WA_REDIRECT_START -->.*?<!-- SPARK_DIRECT_WA_REDIRECT_END -->', '', html, flags=re.S)
html = re.sub(r'<!-- SPARK_WEBVIEW_WA_FIX_START -->.*?<!-- SPARK_WEBVIEW_WA_FIX_END -->', '', html, flags=re.S)

webview_wa_fix = r"""
<!-- SPARK_WEBVIEW_WA_FIX_START -->
<script>
(function(){
  function getAbsentListFromDom(){
    var names = [
      "Adarsh", "Sanketh", "Manish", "Keerthan", "Shashwath",
      "Sagar", "Rahil", "Vishwa", "Neeraj", "Shushanth",
      "Bhavish", "Divya", "Ajay Naik"
    ];
    var absentList = [];
    var rows = document.querySelectorAll("#sparkSecListBox .spark-sec-row");
    if(rows && rows.length === names.length){
      rows.forEach(function(r, idx){
        if(r.classList.contains("is-absent")){
          absentList.push(names[idx]);
        }
      });
    }
    return absentList;
  }

  function saveAbsentImage(uName, dStr, absentList){
    try {
      var canvas = document.createElement("canvas");
      var width = 1080;
      var rowH = 74;
      var topH = 240;
      var botH = 110;
      var midH = Math.max(220, absentList.length * rowH + 50);
      canvas.width = width;
      canvas.height = topH + midH + botH;

      var ctx = canvas.getContext("2d");
      ctx.fillStyle = "#fcfbf8";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.fillStyle = "#0f172a";
      ctx.fillRect(0, 0, width, 165);

      ctx.fillStyle = "#fca5a5";
      ctx.font = "bold 26px sans-serif";
      ctx.fillText("ABSENT LIST", 54, 62);

      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 40px sans-serif";
      ctx.fillText((uName ? uName + " · " : "") + dStr, 54, 120);

      ctx.fillStyle = "#334155";
      ctx.font = "bold 28px sans-serif";
      ctx.fillText("Total Absent: " + absentList.length, 54, 212);

      var y = topH + 14;
      if(!absentList.length){
        ctx.fillStyle = "#15803d";
        ctx.font = "bold 34px sans-serif";
        ctx.fillText("None Absent", 54, y + 54);
      } else {
        absentList.forEach(function(name, i){
          ctx.fillStyle = "#fff5f5";
          ctx.fillRect(54, y, width - 108, rowH - 12);
          ctx.strokeStyle = "#fecaca";
          ctx.lineWidth = 2;
          ctx.strokeRect(54, y, width - 108, rowH - 12);

          ctx.fillStyle = "#b91c1c";
          ctx.font = "bold 32px sans-serif";
          ctx.fillText((i + 1) + ". " + name, 78, y + 40);

          ctx.fillStyle = "#dc2626";
          ctx.font = "bold 22px sans-serif";
          ctx.fillText("ABSENT", width - 195, y + 39);

          y += rowH;
        });
      }

      ctx.fillStyle = "#64748b";
      ctx.font = "600 22px sans-serif";
      ctx.fillText(dStr, 54, canvas.height - 42);

      var imgUrl = canvas.toDataURL("image/png");
      var dl = document.createElement("a");
      dl.download = "Absent_" + dStr + ".png";
      dl.href = imgUrl;
      document.body.appendChild(dl);
      dl.click();
      document.body.removeChild(dl);
    } catch(e){}
  }

  function launchWhatsappInWebView(encodedText){
    var waHttpsUrl = "https://api.whatsapp.com/send?text=" + encodedText;
    var waIntentUrl = "intent://send?text=" + encodedText + "#Intent;scheme=whatsapp;package=com.whatsapp;S.browser_fallback_url=" + encodeURIComponent(waHttpsUrl) + ";end";

    // Method 1: Real anchor click with https://api.whatsapp.com (triggers Android App Link for WhatsApp cleanly)
    var a = document.createElement("a");
    a.href = waHttpsUrl;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.style.display = "none";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);

    // Method 2: Android Intent fallback if WebView blocks _blank popup
    setTimeout(function(){
      if(!document.hidden){
        try {
          window.location.assign(waIntentUrl);
        } catch(e){
          window.location.assign(waHttpsUrl);
        }
      }
    }, 350);
  }

  function attachWebviewWaHandler(){
    var waBtn = document.getElementById("sparkSecWaBtn");
    if(!waBtn || waBtn.dataset.sparkWebviewWa === "1") return;
    waBtn.dataset.sparkWebviewWa = "1";

    waBtn.onclick = function(e){
      if(e && e.preventDefault) e.preventDefault();
      var absentList = getAbsentListFromDom();
      var dateInp = document.getElementById("sparkSecDateInput");
      var dStr = (dateInp && dateInp.value) ? dateInp.value : new Date().toISOString().slice(0, 10);
      var badge = document.getElementById("sparkActiveUserBadge");
      var uName = (badge && badge.textContent) ? badge.textContent.trim() : "";

      // 1. Save image to gallery
      saveAbsentImage(uName, dStr, absentList);

      // 2. Build absent-only text & copy to clipboard
      var msgLines = ["*Absent (" + dStr + ")*"];
      if(!absentList.length){
        msgLines.push("None");
      } else {
        absentList.forEach(function(n, idx){
          msgLines.push((idx + 1) + ". " + n);
        });
      }
      var rawText = msgLines.join("\n");
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(rawText).catch(function(){});
      }

      var msgEl = document.getElementById("sparkSecMsg");
      if(msgEl) msgEl.textContent = "Saved image & opening WhatsApp...";

      // 3. Open WhatsApp cleanly in Android WebView
      setTimeout(function(){
        launchWhatsappInWebView(encodeURIComponent(rawText));
      }, 250);
    };
  }

  attachWebviewWaHandler();
  setInterval(attachWebviewWaHandler, 500);
})();
</script>
<!-- SPARK_WEBVIEW_WA_FIX_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", webview_wa_fix + "\n</body>", 1)
else:
    html = html + webview_wa_fix

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix WhatsApp launch inside Android WebView using https and intent fallback" && git push')
print("WEBVIEW WHATSAPP LAUNCH PUSHED! v=", ver)
