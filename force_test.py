with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

target = "18 Chapters Practice App"
replacement = "18 Chapters Practice App ⚡ (Live Test)"

if target in html and replacement not in html:
    html = html.replace(target, replacement, 1)
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("UPDATED index.html SUCCESSFULLY!")
elif replacement in html:
    print("ALREADY HAS LIVE TEST IN index.html!")
else:
    print("WARNING: Exact text not found in index.html!")
