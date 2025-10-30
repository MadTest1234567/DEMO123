import allure
import logging
import re
from utils.allure_formatter import AllureFormatter
from utils.config import STEP_SCREENSHOTS
from playwright.sync_api import expect

# Logging
logger = logging.getLogger(__name__)

class Assertions:
    @staticmethod
    def _unwrap_page(page):
        return getattr(page, '_page', page)

    @staticmethod
    def _log_step(msg):
        logger.info(f"[STEP] {msg}")

    @staticmethod
    def _log_assertion(msg):
        logger.info(f"[ASSERT] {msg}")

    @staticmethod
    def step(message, page=None):
        """Custom step logging with optional screenshot."""
        Assertions._log_step(message)
        with allure.step(message):
            if STEP_SCREENSHOTS and page:
                AllureFormatter.attach_screenshot(Assertions._unwrap_page(page), name=message)

    # Assertions

    @staticmethod
    def expect_url_contains(page, substring, message=None):
        real_page = Assertions._unwrap_page(page)
        msg = message or f"Expect page URL contains '{substring}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(real_page, name=msg)
            expect(real_page).to_have_url(re.compile(re.escape(substring)))

    @staticmethod
    def expect_url_equals(page, url, message=None):
        real_page = Assertions._unwrap_page(page)
        msg = message or f"Expect page URL equals '{url}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(real_page, name=msg)
            expect(real_page).to_have_url(url)

    @staticmethod
    def expect_visible(page, selector, message=None):
        real_page = Assertions._unwrap_page(page)
        msg = message or f"Expect element '{selector}' is visible"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(real_page, name=msg)
            expect(real_page.locator(selector)).to_be_visible()

    @staticmethod
    def expect_hidden(page, selector, message=None):
        real_page = Assertions._unwrap_page(page)
        msg = message or f"Expect element '{selector}' is hidden"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(real_page, name=msg)
            expect(real_page.locator(selector)).to_be_hidden()

    @staticmethod
    def expect_text(page, selector, text, message=None):
        real_page = Assertions._unwrap_page(page)
        msg = message or f"Expect element '{selector}' has text '{text}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(real_page, name=msg)
            expect(real_page.locator(selector)).to_have_text(text)

    @staticmethod
    def expect_value(page, selector, value, message=None):
        real_page = Assertions._unwrap_page(page)
        msg = message or f"Expect element '{selector}' has value '{value}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS:
                AllureFormatter.attach_screenshot(real_page, name=msg)
            expect(real_page.locator(selector)).to_have_value(value)

    @staticmethod
    def assert_in(member, container, message=None, page=None):
        msg = message or f"Assert '{member}' in '{container}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS and page:
                AllureFormatter.attach_screenshot(Assertions._unwrap_page(page), name=msg)
            assert member in container, message or f"{member} not found in {container}"

    @staticmethod
    def assert_not_in(member, container, message=None, page=None):
        msg = message or f"Assert '{member}' not in '{container}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS and page:
                AllureFormatter.attach_screenshot(Assertions._unwrap_page(page), name=msg)
            assert member not in container, message or f"{member} unexpectedly found in {container}"

    @staticmethod
    def assert_true(expr, message=None, page=None):
        msg = message or f"Assert expression is True: {expr}"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS and page:
                AllureFormatter.attach_screenshot(Assertions._unwrap_page(page), name=msg)
            assert expr, message or f"Expression is not True: {expr}"

    @staticmethod
    def assert_false(expr, message=None, page=None):
        msg = message or f"Assert expression is False: {expr}"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS and page:
                AllureFormatter.attach_screenshot(Assertions._unwrap_page(page), name=msg)
            assert not expr, message or f"Expression is not False: {expr}"

    @staticmethod
    def assert_equal(a, b, message=None, page=None):
        msg = message or f"Assert '{a}' == '{b}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS and page:
                AllureFormatter.attach_screenshot(Assertions._unwrap_page(page), name=msg)
            assert a == b, message or f"{a} != {b}"

    @staticmethod
    def assert_not_equal(a, b, message=None, page=None):
        msg = message or f"Assert '{a}' != '{b}'"
        Assertions._log_assertion(msg)
        with allure.step(msg):
            if STEP_SCREENSHOTS and page:
                AllureFormatter.attach_screenshot(Assertions._unwrap_page(page), name=msg)
            assert a != b, message or f"{a} == {b}"
