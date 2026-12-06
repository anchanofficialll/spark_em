import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Stop injecting inline Teacher Portal button beside Attendance on main screen
html = html.replace(
    "injectTeacherOptionBesideAttendance();\n  setInterval(injectTeacherOptionBesideAttendance, 1200);",
    "document.querySelectorAll('.sp-teacher-inline-btn').forEach(function(b){ b.remove(); });"
)

# 2. Enhance Teacher Attendance item inside the yellow-header slide drawer with live approval status
old_teacher_item = r"""      \{
        badge: "T",
        label: "Teacher Attendance Session",
        meta: "Approval",
        onClick: function\(\)\{
          sparkCloseMagDrawer\(\);
          if\(typeof window\.sparkOpenTeacherModal === "function"\)\{
            window\.sparkOpenTeacherModal\(\);
          \}
        \}
      \},"""

new_teacher_item = r"""      {
        badge: "T",
        label: "Teacher Attendance Session",
        meta: (function(){
          try{
            var reqs = JSON.parse(localStorage.getItem("spark_em_teacher_requests_v1") || "{}");
            var aid = localStorage.getItem("spark_em_active_teacher_v1") || "";
            if(aid && reqs[aid]){
              return reqs[aid].status === "approved" ? "Approved" : "Pending";
            }
          }catch(e){}
          return "Admin Gate";
        })(),
        onClick: function(){
          sparkCloseMagDrawer();
          if(typeof window.sparkOpenTeacherModal === "function"){
            window.sparkOpenTeacherModal();
          }
        }
      },"""

if re.search(old_teacher_item, html):
    html = re.sub(old_teacher_item, new_teacher_item, html, count=1)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Keep Teacher Attendance Session exclusively inside slide drawer" && git push')
print("📂 TEACHER PORTAL MOVED INTO SLIDE DRAWER! v=", ver)
