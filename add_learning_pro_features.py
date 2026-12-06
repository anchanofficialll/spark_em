import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_LEARN_PRO_START -->.*?<!-- SPARK_LEARN_PRO_END -->', '', html, flags=re.S)

learn_patch = r"""
<!-- SPARK_LEARN_PRO_START -->
<style id="sparkLearnProCss">
  .sp-learn-card {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    border: 1.5px solid #38bdf8;
    border-radius: 14px;
    padding: 12px 14px;
    margin: 10px 0 12px;
    color: #f8fafc;
  }
  .sp-learn-hdr {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
  }
  .sp-learn-lvl {
    font-size: 13px;
    font-weight: 800;
    color: #38bdf8;
  }
  .sp-learn-xp {
    font-size: 12px;
    font-weight: 800;
    background: rgba(56, 189, 248, 0.16);
    color: #bae6fd;
    padding: 3px 9px;
    border-radius: 999px;
  }
  .sp-xp-bar-bg {
    width: 100%;
    height: 8px;
    background: rgba(255, 255, 255, 0.12);
    border-radius: 999px;
    overflow: hidden;
    margin-bottom: 8px;
  }
  .sp-xp-bar-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #38bdf8, #4ade80);
    transition: width 0.25s ease;
  }
  .sp-learn-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 6px;
    text-align: center;
    font-size: 11px;
  }
  .sp-learn-stat-box {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 9px;
    padding: 6px 4px;
  }
  .sp-learn-stat-val {
    display: block;
    font-size: 13px;
    font-weight: 800;
    color: #f8fafc;
  }
  .sp-learn-stat-lbl {
    color: #94a3b8;
    font-size: 10px;
  }
</style>

<script>
(function(){
  var KEY = "spark_em_learn_pro_v1";

  function loadLearn(){
    var def = {
      xp: 0,
      attempts: 0,
      correct: 0,
      mistakes: 0
    };
    try{
      var raw = localStorage.getItem(KEY);
      if(!raw) return def;
      return Object.assign(def, JSON.parse(raw));
    }catch(e){
      return def;
    }
  }

  function saveLearn(st){
    try{ localStorage.setItem(KEY, JSON.stringify(st)); }catch(e){}
  }

  function getLevelInfo(xp){
    var xpPerLevel = 100;
    var level = Math.floor(xp / xpPerLevel) + 1;
    var intoLevel = xp % xpPerLevel;
    var pct = Math.min(100, Math.round((intoLevel / xpPerLevel) * 100));
    var title = "ITI Rookie";
    if(level >= 10) title = "Spark Grandmaster";
    else if(level >= 6) title = "Circuit Pro";
    else if(level >= 3) title = "Lab Explorer";
    return { level: level, intoLevel: intoLevel, xpPerLevel: xpPerLevel, pct: pct, title: title };
  }

  window.sparkRecordAttempt = function(isCorrect){
    var st = loadLearn();
    st.attempts += 1;
    if(isCorrect){
      st.correct += 1;
      st.xp += 15;
    } else {
      st.mistakes += 1;
      st.xp += 5; // effort XP
    }
    saveLearn(st);
    renderLearnCard();
  };

  function findLearnAnchor(){
    var streakCard = document.getElementById("spStreakCard");
    if(streakCard && streakCard.parentNode){
      return { parent: streakCard.parentNode, before: streakCard.nextSibling };
    }
    var body = document.body;
    return { parent: body, before: body ? body.firstChild : null };
  }

  function renderLearnCard(){
    var st = loadLearn();
    var info = getLevelInfo(st.xp);
    var acc = st.attempts > 0 ? Math.round((st.correct / st.attempts) * 100) : 0;

    var card = document.getElementById("spLearnCard");
    if(!card){
      card = document.createElement("div");
      card.id = "spLearnCard";
      card.className = "sp-learn-card";
      var anc = findLearnAnchor();
      if(anc && anc.parent){
        anc.parent.insertBefore(card, anc.before);
      }
    }

    card.innerHTML =
      '<div class="sp-learn-hdr">' +
        '<div class="sp-learn-lvl">⚡ Lv.' + info.level + ' • ' + info.title + '</div>' +
        '<div class="sp-learn-xp">' + st.xp + ' XP</div>' +
      '</div>' +
      '<div class="sp-xp-bar-bg"><div class="sp-xp-bar-fill" style="width:' + info.pct + '%;"></div></div>' +
      '<div class="sp-learn-stats">' +
        '<div class="sp-learn-stat-box"><span class="sp-learn-stat-val">' + acc + '%</span><span class="sp-learn-stat-lbl">Accuracy</span></div>' +
        '<div class="sp-learn-stat-box"><span class="sp-learn-stat-val">' + st.correct + '</span><span class="sp-learn-stat-lbl">Correct</span></div>' +
        '<div class="sp-learn-stat-box"><span class="sp-learn-stat-val">' + st.mistakes + '</span><span class="sp-learn-stat-lbl">Review</span></div>' +
      '</div>';
  }

  function bindOptionFeedback(){
    document.addEventListener("click", function(e){
      var t = e.target;
      if(!t) return;
      var opt = t.closest("[data-option], .option, .opt, [class*='option']");
      if(!opt) return;
      if(opt.dataset.spLearnDone) return;
      opt.dataset.spLearnDone = "1";
      setTimeout(function(){ delete opt.dataset.spLearnDone; }, 800);

      setTimeout(function(){
        var cls = (opt.className || "").toLowerCase();
        var isWrong = cls.includes("wrong") || cls.includes("incorrect") || cls.includes("err");
        window.sparkRecordAttempt(!isWrong);
      }, 120);
    }, true);
  }

  renderLearnCard();
  bindOptionFeedback();
  setInterval(renderLearnCard, 1200);
})();
</script>
<!-- SPARK_LEARN_PRO_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", learn_patch + "\n</body>", 1)
else:
    html = html + learn_patch

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Add Duolingo-style XP levels and accuracy tracker" && git push')
print("⚡ XP LEVEL + ACCURACY LEARNING CARD PUSHED! v=", ver)
