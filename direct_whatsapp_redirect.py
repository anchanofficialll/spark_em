import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_DIRECT_WA_REDIRECT_START -->.*?<!-- SPARK_DIRECT_WA_REDIRECT_END -->', '', html, flags=re.S)

wa_redirect_block = r"""
<!-- SPARK_DIRECT_WA_REDIRECT_START -->
<script>
(function(){
  function bindDirectWhatsappRedirect(){
    var waBtn = document.getElementById("sparkSecWaBtn");
    if(!waBtn || waBtn.dataset.sparkDirectWaBound === "1") return;
    waBtn.dataset.sparkDirectWaBound = "1";

    waBtn.onclick = function(){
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

      var dateInp = document.getElementById("sparkSecDateInput");
      var dStr = (dateInp && dateInp.value) ? dateInp.value : new Date().toISOString().slice(0, 10);
      var badge = document.getElementById("sparkActiveUserBadge");
      var uName = (badge && badge.textContent) ? badge.textContent.trim() : "";

      // Build and save absent-only image to gallery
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

      try {
        var imgUrl = canvas.toDataURL("image/png");
        var dl = document.createElement("a");
        dl.download = "Absent_" + dStr + ".png";
        dl.href = imgUrl;
        document.body.appendChild(dl);
        dl.click();
        document.body.removeChild(dl);
      } catch(e){}

      // Format absent-only WhatsApp message
      var msgLines = ["*Absent (" + dStr + ")*"];
      if(!absentList.length){
        msgLines.push("None");
      } else {
        absentList.forEach(function(n, idx){
          msgLines.push((idx + 1) + ". " + n);
        });
      }
      var encodedText = encodeURIComponent(msgLines.join("\n"));
      var appSchemeUrl = "whatsapp://send?text=" + encodedText;
      var webWaUrl = "https://api.whatsapp.com/send?text=" + encodedText;

      var msgEl = document.getElementById("sparkSecMsg");
      if(msgEl) msgEl.textContent = "Redirecting to WhatsApp...";

      // Direct redirect into WhatsApp app, with fallback to WhatsApp web/send endpoint
      window.location.href = appSchemeUrl;
      setTimeout(function(){
        if(!document.hidden){
          window.open(webWaUrl, "_blank");
        }
      }, 900);
    };
  }

  bindDirectWhatsappRedirect();
  setInterval(bindDirectWhatsappRedirect, 500);
})();
</script>
<!-- SPARK_DIRECT_WA_REDIRECT_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", wa_redirect_block + "\n</body>", 1)
else:
    html = html + wa_redirect_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Redirect directly to WhatsApp when clicking WhatsApp attendance button" && git push')
print("DIRECT WHATSAPP REDIRECT PUSHED! v=", ver)
