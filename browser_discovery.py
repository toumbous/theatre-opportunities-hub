"""Bounded public-page rendering; no credentials, CAPTCHA bypass or private APIs."""
from urllib.parse import urlsplit

def render(url, selector, allowed, user_agent):
    from playwright.sync_api import sync_playwright, TimeoutError as BrowserTimeout
    if not allowed(url):
        raise RuntimeError("robots.txt disallows browser collection")
    host = urlsplit(url).hostname
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(user_agent=user_agent, accept_downloads=False)
            def route(r):
                # Prevent cross-origin navigations, analytics and unnecessary media.
                request = r.request
                if request.resource_type in ("image","media","font") or (request.is_navigation_request() and urlsplit(request.url).hostname != host):
                    r.abort()
                else:
                    r.continue_()
            page.route("**/*",route)
            response = page.goto(url, wait_until="domcontentloaded",timeout=30000)
            if not response or response.status >= 400:
                raise RuntimeError("Browser HTTP " + str(response.status if response else "unknown"))
            if urlsplit(page.url).hostname != host:
                raise RuntimeError("Unexpected browser redirect")
            try:
                page.locator(selector).first.wait_for(state="attached",timeout=15000)
            except BrowserTimeout:
                pass
            if "just a moment" in page.title().lower():
                raise RuntimeError("Access challenge; not bypassing")
            return page.content(), page.url
        finally:
            browser.close()
