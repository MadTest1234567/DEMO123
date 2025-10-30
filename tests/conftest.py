import pytest
import os
import json
import logging
import sys
from pathlib import Path

from utils.playwright_setup import get_browser, close_browser
from utils.page_wrapper import PageWrapper
from utils.allure_formatter import AllureFormatter

# --- Logging Configuration (global setup for all test logging) ---


def pytest_configure(config):
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter("[%(levelname)s] %(message)s")
    handler.setFormatter(formatter)

    if not logger.hasHandlers():
        logger.addHandler(handler)


# --- Environment Setup ---
PROJECT_NAME = os.getenv("PROJECT_NAME", "default_project")
TEST_ENVIRONMENT = os.getenv("TEST_ENVIRONMENT", "default")
BASE_ENV_PATH = os.path.join("tests", "environment", TEST_ENVIRONMENT)

# --- Fixtures ---


@pytest.fixture(scope="session")
def load_locators():
    """Session-scoped load of full locators JSON (single file read)."""
    locators_path = os.path.join(BASE_ENV_PATH, "locators.json")
    with open(locators_path, "r") as file:
        return json.load(file)


@pytest.fixture(scope="session")
def load_test_data():
    """Session-scoped load of full test data JSON (single file read)."""
    test_data_path = os.path.join(BASE_ENV_PATH, "testData.json")
    with open(test_data_path, "r") as file:
        return json.load(file)


@pytest.fixture(scope="session")
def browser():
    browser, playwright = get_browser()
    yield browser
    close_browser(browser, playwright)


@pytest.fixture
def context(browser, request):
    context = browser.new_context(viewport=None)
    yield context
    context.close()


@pytest.fixture
def locators(load_locators, file_name):
    """Function-scoped subset of locators for the current test file name."""
    if file_name not in load_locators:
        raise KeyError(
            f"Locators key '{file_name}' not found. Available keys: {list(load_locators.keys())}"
        )
    return load_locators[file_name]


@pytest.fixture
def test_data(load_test_data, file_name):
    """Function-scoped subset of test data for the current test file name."""
    if file_name not in load_test_data:
        raise KeyError(
            f"Test data key '{file_name}' not found. Available keys: {list(load_test_data.keys())}"
        )
    return load_test_data[file_name]


@pytest.fixture
def page(context, locators, test_data):
    """Provides a wrapped Playwright page with per-test locators & test data injected."""
    playwright_page = context.new_page()
    wrapped_page = PageWrapper(playwright_page)
    wrapped_page.locators = locators
    wrapped_page.test_data = test_data
    yield wrapped_page
    playwright_page.close()

# New fixture to provide the test-specific key (file name)


@pytest.fixture
def file_name(request):
    # Prefer env var override, else use the test file stem (e.g., test_saucedemo_two)
    return os.getenv("TEST_NAME") or Path(request.node.fspath).stem

# --- Screenshot on Failure for Allure Report ---


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        page = item.funcargs.get("page")
        if page:
            AllureFormatter.attach_screenshot(page, name="Failure Screenshot")
