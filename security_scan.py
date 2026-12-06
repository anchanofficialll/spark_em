import os, re

risky_perms = [
    "READ_SMS", "SEND_SMS", "RECEIVE_SMS",
    "READ_CALL_LOG", "WRITE_CALL_LOG", "PROCESS_OUTGOING_CALLS",
    "SYSTEM_ALERT_WINDOW", "REQUEST_INSTALL_PACKAGES",
    "BIND_ACCESSIBILITY_SERVICE", "WRITE_SETTINGS"
]

suspicious_patterns = [
    r"eval\s*\(",
    r"document\.write\s*\(",
    r"http://(?!localhost|127\.0\.0\.1)",
]

print("🔍 Scanning project for potential warning triggers...\n")

for root_dir, _, files in os.walk("."):
    if ".git" in root_dir:
        continue
    for fn in files:
        if fn.endswith((".html", ".js", ".xml", ".json", ".py")):
            path = os.path.join(root_dir, fn)
            try:
                txt = open(path, "r", encoding="utf-8", errors="ignore").read()
            except Exception:
                continue

            for perm in risky_perms:
                if perm in txt:
                    print(f"⚠️ Risky permission '{perm}' found in {path}")

            for pat in suspicious_patterns:
                if re.search(pat, txt):
                    print(f"⚠️ Pattern '{pat}' found in {path}")

print("\n✅ Scan complete!")
