from playwright.sync_api import sync_playwright

M3U_FILE = "MY.m3u"
CHANNEL_NAME = "ITN Sri Lanka"
ITN_WEB_URL = "https://www.itn.lk/live"

def get_comcities_m3u8():
    found_url = None
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0"
        )
        page = context.new_page()

        def handle_request(request):
            nonlocal found_url
            url = request.url
            # play.comcities.net හෝ main_stream.m3u8 ලින්ක් එක පමණක් තෝරාගැනීම
            if ("index.m3u8 (trusl.com" in url and ".m3u8" in url) or "main_stream.m3u8" in url:
                found_url = url
                print(f"Captured target URL: {url}")

        page.on("request", handle_request)

        try:
            print(f"Opening {ITN_WEB_URL}...")
            page.goto(ITN_WEB_URL, wait_until="domcontentloaded", timeout=45000)
            # වීඩියෝ ප්ලේයරය load වී m3u8 ඉල්ලීම යැවීමට තත්පර 12ක් පමණ රැඳී සිටීම
            for _ in range(12):
                if found_url:
                    break
                page.wait_for_timeout(1000)
        except Exception as e:
            print(f"Page load warning: {e}")
        finally:
            browser.close()

    return found_url

new_url = get_comcities_m3u8()

if new_url:
    with open(M3U_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    updated = False
    for i in range(len(lines) - 1):
        if CHANNEL_NAME in lines[i] and lines[i].startswith("#EXTINF"):
            if lines[i + 1].strip() != new_url:
                lines[i + 1] = new_url + "\n"
                updated = True
                print(f"Updated line {i + 2} in {M3U_FILE}")
            else:
                print("URL is already up to date.")
            break

    if updated:
        with open(M3U_FILE, "w", encoding="utf-8") as f:
            f.writelines(lines)
else:
    print("Could not capture play.comcities.net M3U8 URL.")
