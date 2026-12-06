import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_EXAM_READINESS_START -->.*?<!-- SPARK_EXAM_READINESS_END -->', '', html, flags=re.S)

feature_block = r"""
<!-- SPARK_EXAM_READINESS_START -->
<script>
(function(){
  var STORAGE_KEY = "spark_em_exam_stats_v1";

  function loadStats(){
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"answered":0,"correct":0,"chapters":{}}');
    } catch(e){
      return { answered: 0, correct: 0, chapters: {} };
    }
  }

  function saveStats(st){
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(st));
    } catch(e){}
  }

  // Expose lightweight helper for exam analytics without altering existing UI flow
  window.sparkExamTracker = {
    record: function(chapterName, isCorrect){
      var st = loadStats();
      st.answered += 1;
      if(isCorrect) st.correct += 1;
      var ch = chapterName || "General EM";
      if(!st.chapters[ch]) st.chapters[ch] = { right: 0, total: 0 };
      st.chapters[ch].total += 1;
      if(isCorrect) st.chapters[ch].right += 1;
      saveStats(st);
      return st;
    },
    getSummary: function(){
      var st = loadStats();
      var acc = st.answered > 0 ? Math.round((st.correct / st.answered) * 100) : 0;
      var weakest = null;
      var lowestRatio = 1.01;
      Object.keys(st.chapters).forEach(function(k){
        var item = st.chapters[k];
        if(item.total >= 2){
          var ratio = item.right / item.total;
          if(ratio < lowestRatio){
            lowestRatio = ratio;
            weakest = { chapter: k, accuracy: Math.round(ratio * 100), total: item.total };
          }
        }
      });
      return {
        answered: st.answered,
        correct: st.correct,
        accuracy: acc,
        weakestChapter: weakest
      };
    },
    reset: function(){
      saveStats({ answered: 0, correct: 0, chapters: {} });
    }
  };
})();
</script>
<!-- SPARK_EXAM_READINESS_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", feature_block + "\n</body>", 1)
else:
    html = html + feature_block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add lightweight exam accuracy and weak chapter tracker" && git push')
print("EXAM READINESS TRACKER ADDED & PUSHED! v=", ver)
