from playwright.sync_api import sync_playwright
from utils.config import BROWSER, HEADLESS

def get_browser():
    browser_name = BROWSER
    headless = HEADLESS
    playwright = sync_playwright().start()
    launch_args = {"headless": headless}
    if browser_name == "chrome":
        browser = playwright.chromium.launch(**launch_args)
    elif browser_name == "firefox":
        browser = playwright.firefox.launch(**launch_args)
    elif browser_name == "webkit":
        browser = playwright.webkit.launch(**launch_args)
    else:
        browser = playwright.chromium.launch(**launch_args)
    return browser, playwright

def close_browser(browser, playwright):
    browser.close()
    playwright.stop()
