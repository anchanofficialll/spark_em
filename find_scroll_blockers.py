import re

with open("index.html", "r", encoding="utf-8", errors="ignore") as f:
    lines = f.readlines()

patterns = [
    r"overflow\s*:\s*hidden",
    r"overflow-y\s*:\s*hidden",
    r"overflow-x\s*:\s*clip",
    r"100vh",
    r"100dvh",
    r"touch-action\s*:\s*none",
    r"preventDefault\s*\(",
]

for idx, line in enumerate(lines, 1):
    for p in patterns:
        if re.search(p, line, flags=re.I):
            print(f"Line {idx} [{p}]: {line.strip()[:120]}")
            break
