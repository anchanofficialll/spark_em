import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Replace confirm-blocked logout with instant WebView-safe logout + hook any Logout button in app
old_fn = re.compile(r'window\.sparkLogoutUser\s*=\s*function\(\)\s*\{.*?\};', re.S)

new_fn = r"""window.sparkLogoutUser = function(ev){
    if(ev){
      ev.preventDefault();
      ev.stopPropagation();
    }
    try{ localStorage.removeItem(SESSION_KEY); }catch(e){}
    syncLegacyKeys(null);
    hideOldWelcomeScreen();
    var pill = document.getElementById("spUserPill");
    if(pill) pill.remove();
    var hasExistingUsers = Object.keys(getUsers()).length > 0;
    sparkSwitchAuthTab(hasExistingUsers ? "login" : "signup");
    var passEl = document.getElementById("spAuthPass");
    if(passEl) passEl.value = "";
    var modal = document.getElementById("spAuthModal");
    if(modal) modal.classList.add("open");
  };

  document.addEventListener("click", function(e){
    var t = e.target;
    if(!t) return;
    if(t.id === "spAuthModal" || (t.closest && t.closest("#spAuthModal"))) return;
    var btn = t.closest("button, a, [role='button'], div, span, li") || t;
    var txt = (btn.innerText || btn.textContent || "").trim().toLowerCase();
    if(txt === "logout" || txt === "log out" || txt === "sign out" || btn.id === "spUserPill"){
      window.sparkLogoutUser(e);
    }
  }, true);"""

if old_fn.search(html):
    html = old_fn.sub(new_fn, html, count=1)
else:
    print("⚠️ Old logout function not found; appending direct hook.")
    html = html.replace("</body>", f"<script>({new_fn})();</script>\n</body>", 1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Fix WebView logout by removing confirm dialog and hooking Logout buttons" && git push')
print("🚪 INSTANT LOGOUT FIXED & PUSHED! v=", ver)
