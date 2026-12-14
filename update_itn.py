
import os
import subprocess

M3U_FILE = "MY.m3u"
CHANNEL_NAME = "ITN Sri Lanka"
ITN_YT_URL = "https://www.youtube.com/@ITNSriLanka/live"
COOKIE_FILE = "cookies.txt"

def get_yt_m3u8():
    cmd = ["yt-dlp", "-g", "-f", "best"]
    if os.path.exists(COOKIE_FILE):
        cmd.extend(["--cookies", COOKIE_FILE])
    cmd.append(ITN_YT_URL)

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        lines = [line.strip() for line in result.stdout.splitlines() if line.strip().startswith("http")]
        if lines:
            return lines[0]
        else:
            print("yt-dlp stderr:", result.stderr)
    except Exception as e:
        print(f"YouTube fetch failed: {e}")
    return None

new_url = get_yt_m3u8()

if new_url:
    with open(M3U_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    updated = False
    for i in range(len(lines) - 1):
        if CHANNEL_NAME in lines[i] and lines[i].startswith("#EXTINF"):
            if lines[i + 1].strip() != new_url:
                lines[i + 1] = new_url + "\n"
                updated = True
            break

    if updated:
        with open(M3U_FILE, "w", encoding="utf-8") as f:
            f.writelines(lines)
        print("MY.m3u updated successfully with ITN stream!")
else:
    print("Could not retrieve a valid M3U8 URL.")
