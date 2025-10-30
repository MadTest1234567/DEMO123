# Test Execution Script: `execute.sh`

This document explains how to use the `execute.sh` script for running Playwright-based tests in this repository.

---

## Purpose

The `execute.sh` script provides a convenient way to:
- Set the test environment dynamically
- Filter tests by marker (pytest tag)
- Specify a custom execution ID for organizing results
- Run a dry-run to list all available tests
- Store Allure results and reports in organized, timestamped directories

---

## Usage

```bash
./execute.sh [--env ENVIRONMENT] [--marker MARKER] [--execution_id EXECUTION_ID] [--dry-run] [pytest args...]
```

### Arguments

- `--env ENVIRONMENT`  
  Set the test environment (default: `default`).  
  Example: `--env dev`

- `--marker MARKER`  
  Run only tests with the specified pytest marker/tag.  
  Example: `--marker smoke`

- `--execution_id EXECUTION_ID`  
  Use a custom execution ID for output directories. If not provided, a timestamp is used.

- `--dry-run`  
  Only collect and list tests without executing them.

- `[pytest args...]`  
  Any additional arguments are passed directly to pytest.

---

## Examples

### 1. Run all tests in the default environment

```bash
./execute.sh
```

### 2. Run all tests in the `dev` environment

```bash
./execute.sh --env dev
```

### 3. Run only smoke tests in the `qa` environment

```bash
./execute.sh --env qa --marker smoke
```

### 4. Run a dry-run (list all tests without executing)

```bash
./execute.sh --dry-run
```

### 5. Specify a custom execution ID

```bash
./execute.sh --execution_id my_run_001
```

### 6. Pass additional pytest arguments

```bash
./execute.sh --env dev --marker regression -v --maxfail=2
```

---

## Output

- **Results Directory:**  
  Allure results are stored in `output/<EXECUTION_ID>/results/`.

- **Report Directory:**  
  Allure HTML reports are generated in `output/<EXECUTION_ID>/report/`.

- **Report Opening:**  
  After test execution, the script automatically generates and opens the Allure report.

---

## Notes

- The script sets the `TEST_ENVIRONMENT` environment variable for use in your tests.
- If no `EXECUTION_ID` is provided, a timestamp is generated for uniqueness.
- The script requires `pytest` and `allure` to be installed and available in your PATH.
- For dry-run mode, only test collection is performed (no tests are executed).

---

## Troubleshooting

- If you see errors about missing `allure`, ensure the Allure CLI is installed and available in your PATH.
- Make sure the `output/` directory is writable.
- For custom environments, ensure the corresponding configuration files exist.

---

## Example Output Structure

```
output/
  20240528_153012/
    results/
      ... (Allure raw results)
    report/
      ... (Allure HTML report)
```

---

## See Also

- [README.md](./README.md) for overall project usage.
- [Allure Documentation](https://docs.qameta.io/allure/) for report viewing and CLI installation.

---