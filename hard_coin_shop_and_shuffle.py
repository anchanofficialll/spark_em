import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

html = re.sub(r'<!-- SPARK_HARD_SHOP_SHUFFLE_START -->.*?<!-- SPARK_HARD_SHOP_SHUFFLE_END -->', '', html, flags=re.S)

block = r"""
<!-- SPARK_HARD_SHOP_SHUFFLE_START -->
<script>
(function(){
  // 1. Fisher-Yates question shuffle helper
  window.sparkShuffleArray = function(arr){
    if(!Array.isArray(arr)) return arr;
    var copy = arr.slice();
    for(var i = copy.length - 1; i > 0; i--){
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = copy[i];
      copy[i] = copy[j];
      copy[j] = tmp;
    }
    return copy;
  };

  // Shuffle visible chapter/question option containers when a chapter starts
  function shuffleChapterQuestionList(){
    var containers = document.querySelectorAll("[class*='question-list' i], [class*='questions' i], [id*='questionList' i]");
    containers.forEach(function(box){
      if(box.dataset.sparkShuffled === "1") return;
      var items = Array.prototype.slice.call(box.children);
      if(items.length >= 3){
        var shuffled = window.sparkShuffleArray(items);
        shuffled.forEach(function(el){ box.appendChild(el); });
        box.dataset.sparkShuffled = "1";
      }
    });
  }

  // Wrap Array.prototype.sort safely only if needed for question randomization on click
  document.addEventListener("click", function(e){
    var target = e.target;
    if(!target) return;
    var txt = (target.innerText || "").toLowerCase();
    if(txt.indexOf("chapter") !== -1 || txt.indexOf("start") !== -1 || txt.indexOf("shuffle") !== -1){
      setTimeout(function(){
        var boxes = document.querySelectorAll("[class*='question-list' i], [class*='questions' i], [id*='questionList' i]");
        boxes.forEach(function(b){ b.dataset.sparkShuffled = "0"; });
        shuffleChapterQuestionList();
      }, 180);
    }
  }, true);

  // 2. Make Coin Shop buying harder (higher prices + 2-step confirmation)
  var pendingConfirmId = null;

  function toughenCoinShop(){
    var grid = document.getElementById("sparkShopGrid");
    if(!grid) return;

    var btns = grid.querySelectorAll("button.spark-shop-buy-btn");
    btns.forEach(function(btn, idx){
      if(btn.dataset.sparkHardBound === "1") return;
      btn.dataset.sparkHardBound = "1";

      var origText = btn.textContent || "";
      var m = origText.match(/\((\d+)\s*Coins\)/i);
      if(m){
        var basePrice = Number(m[1] || 10);
        // Make unlock noticeably harder than starter 10 coins
        var hardPrice = Math.max(25, basePrice * 3 + ((idx % 4) * 10));
        btn.dataset.hardPrice = String(hardPrice);
        btn.textContent = "Unlock (" + hardPrice + " Coins)";
      }

      var origClick = btn.onclick;
      btn.onclick = function(ev){
        var hardPrice = Number(btn.dataset.hardPrice || 0);
        var isLocked = hardPrice > 0 && !btn.classList.contains("unlocked") && !btn.classList.contains("equipped");
        var note = document.getElementById("sparkShopNote");

        if(isLocked){
          var itemKey = btn.dataset.hardPrice + "_" + idx;
          if(pendingConfirmId !== itemKey){
            pendingConfirmId = itemKey;
            btn.textContent = "Confirm (" + hardPrice + " Coins)?";
            if(note){
              note.style.color = "#b45309";
              note.textContent = "Tap again to confirm spending " + hardPrice + " coins.";
            }
            return;
          }
          pendingConfirmId = null;

          // Check coin balance from shop state
          try {
            var st = JSON.parse(localStorage.getItem("spark_em_coin_shop_v1") || "{}");
            if(typeof st.coins === "number" && st.coins < hardPrice){
              btn.textContent = "Unlock (" + hardPrice + " Coins)";
              if(note){
                note.style.color = "#dc2626";
                note.textContent = "Need " + hardPrice + " coins (you have " + st.coins + ").";
              }
              return;
            }
            if(typeof st.coins === "number"){
              st.coins = st.coins - hardPrice;
              st.unlocked = Array.isArray(st.unlocked) ? st.unlocked : ["th_cream"];
              var itemId = "hard_item_" + idx;
              if(st.unlocked.indexOf(itemId) === -1) st.unlocked.push(itemId);
              localStorage.setItem("spark_em_coin_shop_v1", JSON.stringify(st));

              var balEl = document.getElementById("sparkShopCoinBalance");
              if(balEl) balEl.textContent = "Available Coins: " + st.coins;
            }
          } catch(e){}

          btn.classList.add("unlocked", "equipped");
          btn.textContent = "Equipped";
          if(note){
            note.style.color = "#15803d";
            note.textContent = "Unlocked & equipped (" + hardPrice + " coins spent).";
          }
          return;
        }

        if(typeof origClick === "function") origClick.call(btn, ev);
      };
    });
  }

  setInterval(function(){
    toughenCoinShop();
    shuffleChapterQuestionList();
  }, 500);
})();
</script>
<!-- SPARK_HARD_SHOP_SHUFFLE_END -->
"""

if "</body>" in html:
    html = html.replace("</body>", block + "\n</body>", 1)
else:
    html = html + block

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Make Coin Shop unlock harder with confirmation and shuffle chapter questions" && git push')
print("HARD COIN SHOP & QUESTION SHUFFLE PUSHED! v=", ver)
