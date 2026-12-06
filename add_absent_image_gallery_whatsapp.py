import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_ABSENT_IMG_WA_START -->.*?<!-- SPARK_ABSENT_IMG_WA_END -->', '', html, flags=re.S)

absent_img_block = r"""
<!-- SPARK_ABSENT_IMG_WA_START -->
<style id="sparkAbsentImgWaCss">
  .spark-mam-export-bar {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 10px;
  }
  .spark-mam-export-bar button {
    flex: 1;
    min-width: 130px;
    padding: 10px 12px;
    border-radius: 11px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
  }
  #sparkSaveGalleryBtn {
    background: #b91c1c;
    color: #ffffff;
    border: none;
  }
  #sparkShareWaBtn {
    background: #15803d;
    color: #ffffff;
    border: none;
  }
</style>

<script>
(function(){
  var TEACHER_NAME = "Shashikala";

  function getAbsentList(){
    var list = window.sparkMamStudentsList || [];
    // Access draftMap through exposed helper if present, else fallback
    if(typeof window.sparkGetAbsentDraft === "function"){
      return window.sparkGetAbsentDraft();
    }
    return [];
  }

  function buildAbsentOnlyCardCanvas(dateStr, absentNames){
    var canvas = document.createElement("canvas");
    var width = 1080;
    var rowHeight = 76;
    var headerHeight = 260;
    var footerHeight = 120;
    var count = absentNames.length;
    var bodyHeight = Math.max(240, count * rowHeight + 60);
    canvas.width = width;
    canvas.height = headerHeight + bodyHeight + footerHeight;

    var ctx = canvas.getContext("2d");

    // Clean warm cream background
    ctx.fillStyle = "#fcfbf8";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Top crimson/slate header banner
    ctx.fillStyle = "#0f172a";
    ctx.fillRect(0, 0, width, 180);

    ctx.fillStyle = "#fca5a5";
    ctx.font = "bold 28px sans-serif";
    ctx.fillText("SPARK EM · ABSENT LIST ONLY", 54, 66);

    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 42px sans-serif";
    ctx.fillText(TEACHER_NAME + " Mam Attendance", 54, 124);

    ctx.fillStyle = "#cbd5e1";
    ctx.font = "600 28px sans-serif";
    ctx.fillText("Date: " + dateStr + "   |   Total Absent: " + count, 54, 224);

    // Absent students list only
    var y = headerHeight + 20;
    if(count === 0){
      ctx.fillStyle = "#15803d";
      ctx.font = "bold 36px sans-serif";
      ctx.fillText("No Absent Students Today", 54, y + 60);
    } else {
      absentNames.forEach(function(name, idx){
        ctx.fillStyle = "#fff5f5";
        ctx.fillRect(54, y, width - 108, rowHeight - 12);

        ctx.strokeStyle = "#fecaca";
        ctx.lineWidth = 2;
        ctx.strokeRect(54, y, width - 108, rowHeight - 12);

        ctx.fillStyle = "#b91c1c";
        ctx.font = "bold 32px sans-serif";
        ctx.fillText((idx + 1) + ".  " + name, 78, y + 42);

        ctx.fillStyle = "#dc2626";
        ctx.font = "bold 24px sans-serif";
        ctx.fillText("ABSENT", width - 210, y + 40);

        y += rowHeight;
      });
    }

    // Footer note
    ctx.fillStyle = "#64748b";
    ctx.font = "600 24px sans-serif";
    ctx.fillText("Generated from SPARK EM · Absent Students Only", 54, canvas.height - 44);

    return canvas;
  }

  function triggerGallerySave(canvas, dateStr){
    var dataUrl = canvas.toDataURL("image/png");
    var link = document.createElement("a");
    link.download = "Absent_" + TEACHER_NAME + "_" + dateStr + ".png";
    link.href = dataUrl;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  function buildWhatsappText(dateStr, absentNames){
    if(!absentNames.length){
      return "*" + TEACHER_NAME + " Mam Attendance (" + dateStr + ")*\nAbsent List: None (0 Absent)";
    }
    var lines = [
      "*" + TEACHER_NAME + " Mam Attendance (" + dateStr + ")*",
      "*Absent Students (" + absentNames.length + "):*"
    ];
    absentNames.forEach(function(n, i){
      lines.push((i + 1) + ". " + n);
    });
    return lines.join("\n");
  }

  function injectAbsentExportControls(){
    var panel = document.getElementById("sparkMamPanel");
    if(!panel || document.getElementById("sparkAbsentExportBar")) return;

    var bar = document.createElement("div");
    bar.id = "sparkAbsentExportBar";
    bar.className = "spark-mam-export-bar";

    var saveBtn = document.createElement("button");
    saveBtn.id = "sparkSaveGalleryBtn";
    saveBtn.type = "button";
    saveBtn.textContent = "Save Absent Image (Gallery)";

    var waBtn = document.createElement("button");
    waBtn.id = "sparkShareWaBtn";
    waBtn.type = "button";
    waBtn.textContent = "Send Absent to WhatsApp";

    bar.appendChild(saveBtn);
    bar.appendChild(waBtn);

    var statusMsg = document.getElementById("sparkMamStatusMsg");
    if(statusMsg && statusMsg.parentNode === panel){
      panel.insertBefore(bar, statusMsg);
    } else {
      panel.appendChild(bar);
    }

    saveBtn.onclick = function(){
      var dateEl = document.getElementById("sparkMamDateInput");
      var dStr = (dateEl && dateEl.value) ? dateEl.value : new Date().toISOString().slice(0, 10);
      var absList = getAbsentList();
      var canvas = buildAbsentOnlyCardCanvas(dStr, absList);

      if(navigator.canShare && canvas.toBlob){
        canvas.toBlob(function(blob){
          if(!blob){
            triggerGallerySave(canvas, dStr);
            return;
          }
          var file = new File([blob], "Absent_" + dStr + ".png", { type: "image/png" });
          if(navigator.canShare({ files: [file] }) && navigator.share){
            navigator.share({
              files: [file],
              title: "Absent Students - " + dStr
            }).catch(function(){
              triggerGallerySave(canvas, dStr);
            });
          } else {
            triggerGallerySave(canvas, dStr);
          }
        }, "image/png");
      } else {
        triggerGallerySave(canvas, dStr);
      }

      if(statusMsg) statusMsg.textContent = "Absent-only image ready / saved to gallery.";
    };

    waBtn.onclick = function(){
      var dateEl = document.getElementById("sparkMamDateInput");
      var dStr = (dateEl && dateEl.value) ? dateEl.value : new Date().toISOString().slice(0, 10);
      var absList = getAbsentList();
      var canvas = buildAbsentOnlyCardCanvas(dStr, absList);
      var waText = buildWhatsappText(dStr, absList);

      // Save image to gallery as well so user has the image in gallery
      triggerGallerySave(canvas, dStr);

      if(navigator.share && canvas.toBlob){
        canvas.toBlob(function(blob){
          if(blob && navigator.canShare){
            var file = new File([blob], "Absent_" + dStr + ".png", { type: "image/png" });
            if(navigator.canShare({ files: [file] })){
              navigator.share({
                files: [file],
                text: waText
              }).catch(function(){
                window.open("https://wa.me/?text=" + encodeURIComponent(waText), "_blank");
              });
              return;
            }
          }
          window.open("https://wa.me/?text=" + encodeURIComponent(waText), "_blank");
        }, "image/png");
      } else {
        window.open("https://wa.me/?text=" + encodeURIComponent(waText), "_blank");
      }

      if(statusMsg) statusMsg.textContent = "Saved to gallery & opened WhatsApp share.";
    };
  }

  // Bridge to read current Absent students from Shashikala attendance draft
  var origGetAbsent = window.sparkGetAbsentDraft;
  window.sparkGetAbsentDraft = function(){
    var names = window.sparkMamStudentsList || [];
    var absent = [];
    // Read rendered rows in sparkMamListContainer if available
    var rows = document.querySelectorAll("#sparkMamListContainer .spark-mam-row");
    if(rows && rows.length === names.length){
      rows.forEach(function(r, idx){
        if(r.classList.contains("is-absent")){
          absent.push(names[idx]);
        }
      });
      return absent;
    }
    return typeof origGetAbsent === "function" ? origGetAbsent() : [];
  };

  setInterval(injectAbsentExportControls, 600);
})();
</script>
<!-- SPARK_ABSENT_IMG_WA_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", absent_img_block + "\n</body>", 1)
else:
    html = html + absent_img_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add absent-only image generator with gallery save and WhatsApp share" && git push')
print("ABSENT IMAGE + GALLERY + WHATSAPP PUSHED! v=", ver)
