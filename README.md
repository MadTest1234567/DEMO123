# Python Playwright Automation Framework

## Features
- Pytest-based test runner
- Playwright for browser automation
- Modular test organization (one feature per file in `tests/testList/`)
- CI/CD ready (see `.github/workflows/ci.yml`)
- Dockerized for easy deployment and export

## Structure
- `tests/testList/`: Place each feature test in its own file (e.g., `login.py`, `logout.py`)
- `utils/`: Playwright setup and utility functions
- `conftest.py`: Pytest fixtures for browser management

## Project File Structure

```
pythonPytest/
├── Dockerfile
├── pytest.ini
├── requirements.txt
├── README.md
├── .gitignore
├── .github/
│   └── workflows/
│       └── ci.yml
├── tests/
│   ├── conftest.py
│   └── testList/
│       ├── login.py
│       ├── logout.py
│       └── userRegister.py
├── utils/
│   ├── __init__.py
│   └── playwright_setup.py
└── ...
```

### Key Folders & Files
- `tests/testList/`: One test script per feature (single test per file, e.g., `login.py`).
- `tests/conftest.py`: Pytest fixtures, Allure screenshot hooks, and global test setup/teardown.
- `utils/`: Utility modules (e.g., Playwright browser setup, custom helpers, selectors, data builders).
- `utils/config.py`: Centralized configuration and environment variable management (loads from `.env`).
- `utils/selectors.py`: Page selectors for maintainability and reusability.
- `utils/data_builders.py`: Test data builders for dynamic and unique test data.
- `utils/helpers.py`: Custom helper functions for common browser actions (e.g., login, navigation).
- `.env.example`: Template for environment variables (copy to `.env` and edit as needed).
- `.github/workflows/ci.yml`: GitHub Actions workflow for CI/CD.
- `Dockerfile`: Containerizes the framework for deployment/export.
- `requirements.txt`: Python dependencies.
- `pytest.ini`: Pytest configuration.
- `.gitignore`: Standard Python, Playwright, and test output ignores.

## Extra Features & Recommendations (as a Testing Architect)
- **Allure Reporting**: Integrated with screenshot capture on failure.
- **Parallel Test Execution**: Use `pytest -n auto` (add `pytest-xdist` to requirements for parallel runs).
- **Environment Management**: Add a `config.py` or `.env` for URLs, credentials, and environment toggling.
- **Test Data Management**: Use a `data/` folder or fixtures for test data and data builders.
- **Selectors Management**: Store selectors in `utils/selectors.py` for maintainability.
- **Custom Commands/Helpers**: Place reusable browser actions in `utils/` (e.g., login helpers, waiters).
- **Test Tags/Markers**: Use `@pytest.mark.smoke`, `@pytest.mark.regression` for test categorization.
- **Pre/Post Hooks**: Extend `conftest.py` for setup/teardown, browser context, and reporting.
- **CI/CD Ready**: Out-of-the-box GitHub Actions workflow, easy to adapt for Azure DevOps, GitLab, Jenkins, etc.
- **Dockerized**: Ensures consistent, reproducible test runs in any environment.
- **Exportable Reports**: Allure HTML reports can be archived and shared.
- **Extensible**: Add more utilities, page objects, or test types as needed.

## Running Tests

### Locally
```bash
pip install -r requirements.txt
playwright install
pytest
```

### Dry Run (list all tests)
```bash
pytest --collect-only
```

### Run Tests with Markers
To run only tests with a specific marker (e.g., smoke):
```bash
pytest -m smoke
```

### In Docker
```bash
docker build -t playwright-tests .
docker run --rm playwright-tests
```

## CI/CD
- See `.github/workflows/ci.yml` for GitHub Actions setup.

## Adding Tests
- Add a new file in `tests/testList/` for each feature (e.g., `signup.py`).
- Each file should contain only one test function.

## Exporting/Deployment
- Use the Dockerfile to build and export the framework as a container.

## Allure Reporting

### Generate Allure Results
Run your tests and collect Allure results:
```powershell
pytest
```
Or, to run only tests with a specific marker (e.g., smoke):
```powershell
pytest -m smoke
```

### Generate and View Allure HTML Report
Generate the HTML report:
```powershell
allure generate output --clean -o output/allure-report
```

Open the report in your browser:
```powershell
allure open output/allure-report
```

### Screenshots on Failure
Screenshots are automatically attached to the Allure report for failed tests.

### Allure CLI Installation
- Download from: https://docs.qameta.io/allure/
- Or use: `winget install Qameta.Allure`

## Example: Running with Parallelism

To run tests in parallel using all available CPU cores:
```bash
pytest -n auto
```

Or, to run with a specific number of workers (e.g., 3):
```bash
pytest -n 3
```

## Example: Using Environment Variables
Add a `.env` file or `config.py`:
```
BASE_URL=https://example.com
LOGIN_USER=testuser
LOGIN_PASS=secret
```
And load them in your tests or fixtures.

## Example: Using Selectors and Helpers in a Test
```python
from utils.selectors import get_login_selectors
from utils.helpers import login
from utils.config import BASE_URL, LOGIN_USER, LOGIN_PASS

def test_login(browser):
    page = browser.new_page()
    selectors = get_login_selectors()
    login(page, LOGIN_USER, LOGIN_PASS, selectors)
    assert "dashboard" in page.url
    page.close()
```

## Example: Using Data Builders
```python
from utils.data_builders import build_user_data

def test_user_registration(browser):
    user_data = build_user_data()
    # Use user_data["username"], user_data["password"], etc. in your test
```

## Further Documentation & Best Practices

### Test Tagging & Selective Execution
- Use `@pytest.mark.smoke`, `@pytest.mark.regression`, etc. to tag tests.
- Run only smoke tests: `pytest -m smoke`

### Custom Pytest Plugins & Hooks
- Extend `conftest.py` for custom reporting, browser context management, or advanced hooks.
- Example: Add a fixture for authenticated sessions, or a hook for custom logging.

### Test Data & Fixtures
- Use `utils/data_builders.py` for dynamic data.
- Use `pytest` fixtures for reusable setup (e.g., user creation, login state).

### Page Object Model (POM)
- For large projects, create a `pages/` folder and implement Page Object classes for each page/feature.
- Example: `pages/login_page.py` with methods for login actions and assertions.

### Reporting & Artifacts
- Allure reports are generated with screenshots on failure.
- Store reports in CI artifacts for traceability.

### CI/CD Integration
- The provided GitHub Actions workflow can be adapted for Azure DevOps, GitLab CI, Jenkins, etc.
- Add steps to archive Allure reports as build artifacts.

### Docker & Environment Parity
- Use the Dockerfile for local, CI, and production-like test runs.
- Mount a `.env` file or pass environment variables as needed.

### Scalability & Maintenance
- Keep tests atomic and independent.
- Use helpers and data builders to avoid duplication.
- Regularly refactor selectors and utilities for maintainability.

### Security & Secrets
- Never commit real credentials or secrets. Use `.env` and secret managers in CI/CD.

