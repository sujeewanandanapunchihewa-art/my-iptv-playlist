from playwright.sync_api import sync_playwright

M3U_FILE = "MY.m3u"
CHANNEL_NAME = "ITN Sri Lanka"
ITN_WEB_URL = "https://www.itn.lk/live/"

def get_m3u8_via_browser():
    found_url = None
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()

        def handle_request(request):
            nonlocal found_url
            if ".m3u8" in request.url and not found_url:
                found_url = request.url

        page.on("request", handle_request)
        try:
            page.goto(ITN_WEB_URL, wait_until="networkidle", timeout=30000)
            page.wait_for_timeout(5000)
        except Exception as e:
            print(f"Page load warning: {e}")
        finally:
            browser.close()
    return found_url

new_url = get_m3u8_via_browser()

if new_url:
    print(f"Found M3U8: {new_url}")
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
        print("MY.m3u updated successfully!")
else:
    print("Could not capture M3U8 URL from network requests.")
