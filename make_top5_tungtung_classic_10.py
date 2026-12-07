import os
import json
import subprocess
from PIL import Image, ImageDraw, ImageFont

OUT_PATH = "/sdcard/Download/Top_5_TungTung_Classic_10.mp4"
WORK_DIR = "work_tungtung_classic_10"
os.makedirs(WORK_DIR, exist_ok=True)

TITLE_LINE1 = "TOP 5 FUNNIEST"
TITLE_LINE2 = "TUNG TUNG MOMENTS"
CTA_TEXT = "Comment your favorite part, best gets pinned!"

# 42.0s Fast-Pacing Total — Fresh Viral Clips (Auto-End Lock plays till punchline ending)
CLIPS = [
    {"rank": 5, "tag": "[TUNG X DOCTOR]",   "url": "https://www.youtube.com/watch?v=hlU_fvS7R-w", "dur": 7.5},
    {"rank": 4, "tag": "[TUNG COMEBACK]",   "url": "https://www.youtube.com/watch?v=kLyZr6ty7Fk", "dur": 8.0},
    {"rank": 3, "tag": "[TUNG VS RAVAN]",   "url": "https://www.youtube.com/watch?v=FOVSfLSqC58", "dur": 8.5},
    {"rank": 2, "tag": "[SAHUR ANIMATION]", "url": "https://www.youtube.com/watch?v=75TTfBlmQ0A", "dur": 8.5},
    {"rank": 1, "tag": "[BRAINROT VS MC]",  "url": "https://www.youtube.com/watch?v=fbCO9LRUGu4", "dur": 9.5},
]

BACKUP_URLS = [
    "https://www.youtube.com/watch?v=DIR__zUF-jg",
    "https://www.youtube.com/watch?v=8292oVwUy4Y",
]

# 720x1280 Classic Proportions (Sharp HD + Under 6 MB Guarantee)
W, H = 720, 1280
TOP_BAR_H = 275
VID_H = 840
Y_MAP = {1: 335, 2: 445, 3: 555, 4: 665, 5: 775}

def load_font(size):
    for path in [
        "/system/fonts/Roboto-Bold.ttf",
        "/system/fonts/DroidSans-Bold.ttf",
        "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def build_overlay(active_rank, out_png):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Top & Bottom Pure Black Bars
    draw.rectangle([0, 0, W, TOP_BAR_H], fill=(0, 0, 0, 255))
    draw.rectangle([0, TOP_BAR_H + VID_H, W, H], fill=(0, 0, 0, 255))

    # Top Header (Line 1 White, Line 2 Cyan)
    f1 = load_font(46)
    b1 = draw.textbbox((0, 0), TITLE_LINE1, font=f1)
    draw.text(((W - (b1[2] - b1[0])) // 2, 78), TITLE_LINE1, font=f1, fill="#FFFFFF")

    f2_size = 48
    while f2_size > 28:
        f2 = load_font(f2_size)
        b2 = draw.textbbox((0, 0), TITLE_LINE2, font=f2)
        if (b2[2] - b2[0]) <= W - 40:
            break
        f2_size -= 2
    draw.text(((W - (b2[2] - b2[0])) // 2, 148), TITLE_LINE2, font=f2, fill="#5CE1E6")

    # Yellow Rank Numbers (1. to 5.) + Progressive White Tags
    num_font = load_font(62)
    tag_font = load_font(36)
    tags_by_rank = {c["rank"]: c["tag"] for c in CLIPS}

    for r in range(1, 6):
        y = Y_MAP[r]
        draw.text((28, y), f"{r}.", font=num_font, fill="#FFE600", stroke_width=4, stroke_fill="#000000")
        if r >= active_rank:
            draw.text((108, y + 14), tags_by_rank[r], font=tag_font, fill="#FFFFFF", stroke_width=4, stroke_fill="#000000")

    # Bottom CTA Pill
    cta_font = load_font(23)
    cb = draw.textbbox((0, 0), CTA_TEXT, font=cta_font)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    px, py = (W - cw) // 2, 1168
    draw.rounded_rectangle([px - 18, py - 10, px + cw + 18, py + ch + 14], radius=12, fill=(25, 25, 25, 235))
    draw.text((px, py), CTA_TEXT, font=cta_font, fill="#FFFFFF")

    img.save(out_png)

def try_download(url, out_file):
    attempts = [
        [],
        ["--extractor-args", "youtube:player_client=tv,web"],
        ["--extractor-args", "youtube:player_client=web_safari,web"],
        ["--extractor-args", "youtube:player_client=mweb"],
    ]
    for extra in attempts:
        if os.path.exists(out_file):
            os.remove(out_file)
        res = subprocess.run([
            "yt-dlp", "--no-check-certificates", "--force-ipv4", "--js-runtimes", "node",
            "--sleep-requests", "2", *extra,
            "-f", "bv*[height<=720]+ba/b[height<=720]/bv*[height<=480]+ba/b[height<=480]/b",
            "--merge-output-format", "mp4", "-o", out_file, url,
        ])
        if res.returncode == 0 and os.path.exists(out_file) and os.path.getsize(out_file) > 10000:
            return True
    return False

def download_clip_safe(url, out_file):
    if os.path.exists(out_file) and os.path.getsize(out_file) > 10000:
        return
    if try_download(url, out_file):
        return
    print(f"[!] Primary failed ({url}), switching to backup clip...")
    for b_url in BACKUP_URLS:
        if try_download(b_url, out_file):
            return
    raise RuntimeError(f"All download attempts failed for {url}")

def probe_media(path):
    res = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
        "-of", "json", path,
    ], capture_output=True, text=True)
    try:
        data = json.loads(res.stdout)
        dur = float(data.get("format", {}).get("duration", 10.0))
        has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
        return dur, has_audio
    except Exception:
        return 10.0, True

def render_segment_to_end(raw_mp4, overlay_png, dur, seg_mp4):
    total_dur, has_audio = probe_media(raw_mp4)
    safe_start = max(0.0, total_dur - dur)
    safe_dur = min(dur, total_dur)

    vf = (
        f"[0:v]scale={W}:{VID_H}:force_original_aspect_ratio=increase,"
        f"crop={W}:{VID_H},pad={W}:{H}:0:{TOP_BAR_H}:black,setsar=1,fps=30[bg];"
        "[bg][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
    )
    cmd = [
        "ffmpeg", "-y", "-ss", f"{safe_start:.2f}", "-t", f"{safe_dur:.2f}", "-i", raw_mp4,
        "-loop", "1", "-t", f"{safe_dur:.2f}", "-i", overlay_png,
    ]
    if has_audio:
        cmd += ["-filter_complex", vf, "-map", "[v]", "-map", "0:a:0"]
    else:
        cmd += [
            "-f", "lavfi", "-t", f"{safe_dur:.2f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-filter_complex", vf, "-map", "[v]", "-map", "2:a:0",
        ]
    cmd += [
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "96k", "-ar", "44100", "-ac", "2",
        "-shortest", seg_mp4,
    ]
    subprocess.run(cmd, check=True)

def main():
    seg_files = []
    for clip in CLIPS:
        r = clip["rank"]
        raw_mp4 = os.path.join(WORK_DIR, f"raw_{r}.mp4")
        ov_png = os.path.join(WORK_DIR, f"ov_{r}.png")
        seg_mp4 = os.path.join(WORK_DIR, f"seg_{r}.mp4")
        print(f"[+] Downloading Rank #{r}...")
        download_clip_safe(clip["url"], raw_mp4)
        build_overlay(r, ov_png)
        print(f"[+] Rendering Rank #{r} ({clip['dur']}s, playing till ending)...")
        render_segment_to_end(raw_mp4, ov_png, clip["dur"], seg_mp4)
        seg_files.append(seg_mp4)

    concat_txt = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_txt, "w") as f:
        for s in seg_files:
            f.write(f"file '{os.path.abspath(s)}'\n")

    print("[+] Encoding Sharp HD Classic Short (Strict <= 6 MB target)...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-vf", "fps=30,setsar=1,format=yuv420p",
        "-c:v", "libx264", "-preset", "fast", "-crf", "25",
        "-maxrate", "800k", "-bufsize", "1100k",
        "-c:a", "aac", "-b:a", "64k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", OUT_PATH,
    ], check=True)
    size_mb = os.path.getsize(OUT_PATH) / (1024 * 1024)
    print(f"[DONE] Saved: {OUT_PATH} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    main()
