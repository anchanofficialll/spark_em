import os

out_path = os.path.expanduser("~/storage/downloads/spark_em_bundle.txt")
os.makedirs(os.path.dirname(out_path), exist_ok=True)

lines = []
lines.append("=== SPARK EM APP SNAPSHOT ===")
lines.append("Folder: " + os.getcwd())
lines.append("Files in folder: " + ", ".join(sorted(os.listdir("."))))
lines.append("")

for fname in ["index.html", "live_app.js"]:
    if os.path.exists(fname):
        with open(fname, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        lines.append(f"--- START {fname} (length={len(content)}) ---")
        lines.append(content)
        lines.append(f"--- END {fname} ---")
        lines.append("")

with open(out_path, "w", encoding="utf-8") as out:
    out.write("\n".join(lines))

print("Saved bundle to:", out_path)
