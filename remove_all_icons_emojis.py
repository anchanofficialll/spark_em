import base64, json, os, re, time

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Remove emoji/symbol characters from UI strings in our injected blocks
emoji_pattern = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U00002702-\U000027B0"
    "\U0000FE0F"
    "]+",
    flags=re.UNICODE
)

# Clean visible text inside custom injected blocks while keeping JS/CSS intact
def clean_injected_block(match):
    block = match.group(0)
    # Strip emojis inside string literals / HTML text
    block = emoji_pattern.sub("", block)
    # Clean specific symbol prefixes like "🔥 " or "⚡ "
    for sym in ["⚡ ", "🔥 ", "✎ ", "👤 ", "🔊 ", "🔇 ", "🎧 ", "📋 ", "✏️ ", "☰ ", "✕ ", "🚀 "]:
        block = block.replace(sym, "")
    block = block.replace("✕", "Close").replace("☰", "Menu").replace("🚀", "").replace("⚡", "")
    return block

for tag in [
    r'<!-- SPARK_NINE_MASTER_START -->.*?<!-- SPARK_NINE_MASTER_END -->',
    r'<!-- SPARK_THREE_IN_ONE_START -->.*?<!-- SPARK_THREE_IN_ONE_END -->',
    r'<!-- SPARK_JOSH_OVERHAUL_START -->.*?<!-- SPARK_JOSH_OVERHAUL_END -->',
    r'<!-- SPARK_GENZ_UPGRADE_START -->.*?<!-- SPARK_GENZ_UPGRADE_END -->',
    r'<!-- SPARK_MAG_DRAWER_START -->.*?<!-- SPARK_MAG_DRAWER_END -->',
]:
    html = re.sub(tag, clean_injected_block, html, flags=re.S)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

b64 = base64.b64encode(html.encode("utf-8")).decode("ascii")
ver = int(time.time())
with open("live_app.js", "w", encoding="utf-8") as f:
    f.write(f"/* v={ver} */\nwindow.__sparkBoot({json.dumps(b64)});")

os.system('git add . && git commit -m "Remove emojis and icons from custom UI controls for clean text labels" && git push')
print("🔤 ALL ICONS & EMOJIS REMOVED! CLEAN TEXT ONLY PUSHED! v=", ver)
