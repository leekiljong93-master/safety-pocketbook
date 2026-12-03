"""Scheduled health-check & warm-up script for the Safety Pocketbook app.

Runs via GitHub Actions on a daily schedule (KST morning & afternoon) using
Playwright Chromium so the app stays responsive during working hours.
"""

import os
import sys
import time
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# Set your deployed app URL here or via GitHub Actions Variable/Secret `APP_URL`
DEFAULT_APP_URL = ""


def main() -> int:
    app_url = (os.environ.get("APP_URL") or DEFAULT_APP_URL).strip()
    if not app_url:
        print("[INFO] APP_URL is not configured yet. Skipping warm-up check.")
        return 0

    print(f"[INFO] Starting warm-up check for: {app_url}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()

        try:
            page.goto(app_url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(5)

            # If Streamlit Community Cloud sleep screen is shown, click the wake-up button
            wake_btn = page.get_by_role("button", name="Yes, get this app back up!")
            if wake_btn.count() > 0 and wake_btn.first.is_visible():
                print("[INFO] App was sleeping. Clicking wake-up button...")
                wake_btn.first.click()
                # Wait for container boot & Streamlit WebSocket initialization
                time.sleep(35)
            else:
                print("[INFO] App is already awake. Keeping session warm...")
                time.sleep(10)

            # Verify page title / main app content rendered
            title = page.title()
            body_text = page.locator("body").inner_text(timeout=15000)
            print(f"[INFO] Page title: {title}")
            if "세이프티 포켓북" in body_text or "Safety" in title or "세이프티" in title:
                print("[SUCCESS] Safety Pocketbook app is awake and responding normally.")
            else:
                print("[INFO] Page loaded; warm-up visit completed.")

        except PlaywrightTimeoutError as e:
            print(f"[WARN] Timed out while waiting for page load: {e}")
            return 1
        finally:
            browser.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
