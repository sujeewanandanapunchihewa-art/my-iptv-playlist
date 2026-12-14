import re
import subprocess
import urllib.request

M3U_FILE = "MY.m3u"
CHANNEL_NAME = "ITN Sri Lanka"
ITN_WEB_URL = "https://www.itn.lk/live/"
ITN_YT_URL = "https://www.youtube.com/@ITNSriLanka/live"

def get_web_m3u8():
    try:
        req = urllib.request.Request(
            ITN_WEB_URL,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        )
        with urllib.request.urlopen(req, timeout=20) as res:
            html = res.read().decode("utf-8", errors="ignore")
        # පිටුව තුළ ඇති index.m3u8 හෝ playlist.m3u8 ලින්ක් එක සෙවීම
        match = re.search(r'(https?://[^\s"\'<>]+?\.m3u8[^\s"\'<>]*)', html)
        if match:
            return match.group(1)
    except Exception as e:
        print(f"Web fetch failed: {e}")
    return None

def get_yt_m3u8():
    try:
        result = subprocess.run(
            ["yt-dlp", "-g", "-f", "best", ITN_YT_URL],
            capture_output=True, text=True, timeout=30
        )
        url = result.stdout.strip().splitlines()[0]
        if url.startswith("http"):
            return url
    except Exception as e:
        print(f"YouTube fetch failed: {e}")
    return None

new_url = get_web_m3u8() or get_yt_m3u8()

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
        print(f"Updated {CHANNEL_NAME} URL successfully.")
    else:
        print("URL unchanged or channel marker not found.")
else:
    print("Could not retrieve a valid M3U8 URL.")
