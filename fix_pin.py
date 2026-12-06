with open("update_spark_tg.py", "r", encoding="utf-8") as f:
    code = f.read()

old_html = '<!-- HIDDEN ADMIN GENERATOR (Opens only after 5 taps on 👤 + PIN) -->'
new_html = '''<!-- HIDDEN ADMIN PIN BOX -->
      <div id="admPinBox" class="sp-card" style="display:none;background:#fffbeb;border-color:#fde68a;">
        <div style="font-weight:800;font-size:13px;margin-bottom:6px;color:#92400e;">👑 Enter Admin PIN</div>
        <div class="sp-row" style="margin-bottom:0;">
          <input id="admPinInp" type="password" class="sp-inp" placeholder="Admin PIN">
          <button class="sp-btn sp-dark" onclick="checkHiddenAdminPin()">Unlock</button>
        </div>
        <div id="admPinErr" style="color:#dc2626;font-size:12px;font-weight:700;margin-top:6px;"></div>
      </div>

      <!-- HIDDEN ADMIN GENERATOR (Opens only after 5 taps on 👤 + PIN) -->'''

old_js = '''  window.tapSecretAdmin = function(){
    tapCount++;
    clearTimeout(tapTimer);
    tapTimer = setTimeout(function(){ tapCount = 0; }, 2000);
    if(tapCount >= 5){
      tapCount = 0;
      var pin = prompt("Enter Admin PIN:");
      if(pin === ADMIN_PIN){
        document.getElementById("hiddenAdmBox").style.display = "block";
      }else if(pin !== null){
        alert("Wrong PIN!");
      }
    }
  };'''

new_js = '''  window.tapSecretAdmin = function(){
    tapCount++;
    clearTimeout(tapTimer);
    tapTimer = setTimeout(function(){ tapCount = 0; }, 2000);
    if(tapCount >= 5){
      tapCount = 0;
      document.getElementById("admPinBox").style.display = "block";
      document.getElementById("admPinInp").value = "";
      document.getElementById("admPinErr").textContent = "";
    }
  };

  window.checkHiddenAdminPin = function(){
    var pin = document.getElementById("admPinInp").value.trim();
    if(pin === ADMIN_PIN){
      document.getElementById("admPinBox").style.display = "none";
      document.getElementById("hiddenAdmBox").style.display = "block";
    }else{
      document.getElementById("admPinErr").textContent = "Wrong PIN!";
    }
  };'''

assert old_html in code and old_js in code, "Pattern not found!"
code = code.replace(old_html, new_html, 1).replace(old_js, new_js, 1)

with open("update_spark_tg.py", "w", encoding="utf-8") as f:
    f.write(code)

print("PATCHED SUCCESSFULLY!")
