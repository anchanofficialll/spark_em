from pathlib import Path

raw = Path("claude_update.py").read_text(encoding="utf-8", errors="ignore")
idx = raw.find("cat > smart_revision.py")
if idx == -1:
    print("Top of claude_update.py:")
    print("\n".join(raw.splitlines()[:12]))
    raise SystemExit(1)

lines = raw[idx:].splitlines()[1:]
if lines and lines[-1].strip() == "PYEOF":
    lines = lines[:-1]

Path("smart_revision.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Wrote smart_revision.py cleanly!")
