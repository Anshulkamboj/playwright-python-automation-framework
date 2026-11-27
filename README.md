# Playwright Python Automation Framework

[![GitHub Actions](https://github.com/Anshulkamboj/playwright-python-automation-framework/actions/workflows/playwright.yml/badge.svg?branch=main)](https://github.com/Anshulkamboj/playwright-python-automation-framework/actions/workflows/playwright.yml)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Playwright](https://img.shields.io/badge/Playwright-Automation-green)
![PyTest](https://img.shields.io/badge/PyTest-Framework-blue)
![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-red)
![Allure](https://img.shields.io/badge/Allure-Reporting-orange)
![Tests](https://img.shields.io/badge/Automated%20Tests-30-green)

A hands-on, modular test automation framework built with **Python, Playwright (async API), and PyTest**. It demonstrates reusable page objects, browser isolation, data-driven testing, form validation, CSV/Excel processing, bulk file upload and download, parallel execution, cross-browser testing, rich failure evidence, and CI/CD configuration.

**Application under test:** [Expand Testing Practice](https://practice.expandtesting.com/) — a public practice application.

This is an independent portfolio project using synthetic test data. It is intended to demonstrate QA automation engineering practices, not to represent a production application or a client project.

## Table of contents

- [Framework capabilities](#framework-capabilities)
- [Technology stack](#technology-stack)
- [Architecture and execution flow](#architecture-and-execution-flow)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Running tests](#running-tests)
- [Data-driven testing and bulk file validation](#data-driven-testing-and-bulk-file-validation)
- [Reporting and debugging](#reporting-and-debugging)
- [CI/CD integration](#cicd-integration)
- [Verified execution results](#verified-execution-results)
- [Known issues and limitations](#known-issues-and-limitations)
- [Security and maintenance](#security-and-maintenance)

## Framework capabilities

| Area               | Implementation                                                                                             |
| ------------------ | ---------------------------------------------------------------------------------------------------------- |
| UI automation      | Playwright async API, locators, actionability checks and web-first assertions                              |
| Design pattern     | Page Object Model (POM), reusable `BasePage`, inheritance and separation of concerns                       |
| Test orchestration | PyTest fixtures, hooks, markers and parameterization                                                       |
| Browser lifecycle  | Session-scoped browser, function-scoped browser context and page                                           |
| Configuration      | Environment-specific YAML files and command-line environment selection                                     |
| Test data          | External CSV and Excel datasets; Pandas and openpyxl readers                                               |
| Business rules     | Required fields, age range, email format and duplicate employee ID validation                              |
| Form validation    | Positive, negative and boundary scenarios; mandatory fields and password mismatch                          |
| File workflows     | Upload, locate uploaded file, download, byte-level integrity verification and local data validation        |
| Scalability        | pytest-xdist worker processes, isolated browser contexts and unique test data                              |
| Browser coverage   | Chromium, Firefox and WebKit; login smoke tests verified on all three                                      |
| Reporting          | pytest-html, Allure, JUnit XML generation and execution logs                                               |
| Failure analysis   | Screenshots, recorded videos, Playwright traces and assertion details                                      |
| CI/CD              | Jenkins declarative pipeline and GitHub Actions workflow, including scheduled runs and artifact publishing |

## Technology stack

| Technology                     | Purpose                                      |
| ------------------------------ | -------------------------------------------- |
| Python 3.11                    | Automation programming language              |
| Playwright / pytest-playwright | Browser automation and browser selection     |
| PyTest / pytest-asyncio        | Test runner and asynchronous test support    |
| pytest-xdist                   | Parallel test execution                      |
| Pandas                         | CSV/Excel data processing                    |
| openpyxl                       | Excel workbook reading                       |
| PyYAML                         | YAML configuration                           |
| pytest-html / allure-pytest    | HTML reports and Allure result generation    |
| Allure Report 2 CLI            | Interactive report generation and viewing    |
| Git / GitHub                   | Source control                               |
| Jenkins / GitHub Actions       | Continuous integration and scheduled testing |

Python dependencies are pinned in `requirements.txt`. Allure CLI is a separate tool; the Python plugin alone does not open interactive reports.

## Architecture and execution flow

```mermaid
flowchart TD
    A[Local CLI or CI pipeline] --> B[PyTest test runner]
    B --> C[Fixtures and hooks in conftest.py]
    C --> D[Environment YAML configuration]
    C --> E[Playwright browser per worker]
    E --> F[Isolated context and page per UI test]
    B --> G[UI test cases]
    F --> G
    G --> H[Page objects]
    H --> I[BasePage reusable actions]
    I --> J[Practice web application]
    B --> K[Data-driven test cases]
    L[CSV and Excel test data] --> M[Data readers and validation utilities]
    M --> K
    M --> G
    G --> N[Assertions and failure evidence]
    K --> N
    N --> O[HTML / Allure / JUnit / artifacts]
```

### Design principles

- **Page Object Model:** Tests describe scenarios and assertions; page classes encapsulate application locators and actions. `BasePage` centralizes common operations such as navigation, clicking, filling, uploads and downloads.
- **Fixture lifecycle:** A browser is reused within a worker session to reduce launch overhead. Each UI test receives a new browser context and page to isolate cookies, sessions and browser state. Browser and context cleanup is handled by fixtures.
- **Asynchronous execution:** Browser operations use `async`/`await`. PyTest-asyncio supports async tests and fixtures. Parallel execution across tests is provided by pytest-xdist processes, not simply by using async functions.
- **External configuration and data:** Environment settings and datasets are separated from test logic. Parameterized cases have identifiable test IDs.
- **Failure reporting:** The `pytest_runtest_makereport` hook exposes test outcomes; teardown collects browser evidence while available and reports it for debugging.
- **Parallel isolation:** Workers have independent browser sessions. Unique registration usernames, uploaded filenames and artifact paths reduce collisions. Data-only tests do not require a browser.

## Project structure

```text
python-playwright/
├── .github/
│   └── workflows/
│       └── playwright.yml          # GitHub Actions workflow
├── pages/
│   ├── base_page.py                # Shared browser actions
│   ├── login_page.py               # Login page object
│   ├── register_page.py            # Registration page object
│   └── bulk_upload_page.py         # File upload/download page object
├── resources/
│   ├── configs/                    # Environment-specific YAML configuration
│   └── test_data/
│       ├── employees.csv
│       ├── employees.xlsx
│       └── registration.csv
├── tests/
│   ├── test_login.py
│   ├── test_registration.py
│   ├── test_form_validation.py
│   ├── test_data_driven.py
│   ├── test_bulk_upload.py
├── utils/
│   ├── csv_reader.py
│   ├── excel_reader.py
│   └── data_validator.py
├── conftest.py                     # Fixtures, options and reporting hooks
├── pytest.ini                      # PyTest defaults and configuration
├── requirements.txt                # Python dependencies
├── Jenkinsfile                     # Jenkins declarative pipeline
├── .gitignore
└── README.md
```

Generated local directories (`.venv/`, `reports/`, `artifacts/`, `logs/`, and Python/PyTest caches) are excluded from version control. File download coverage is currently implemented in `test_bulk_upload.py`; a separate download module is not included in the verified test count.

## Getting started

### Prerequisites

- Git and Python 3.11.
- Internet access to install dependencies and reach the practice application.
- For interactive Allure reports: Node.js/npm, a compatible Java installation, and Allure Report 2 CLI.
- Windows PowerShell is used in the examples and in the configured CI pipelines.

### 1. Clone the repository

```powershell
git clone https://github.com/Anshulkamboj/python-playwright.git
cd python-playwright
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If activation is unavailable, use `.\.venv\Scripts\python.exe` in place of `python` in the remaining commands.

### 3. Install Python packages and browser engines

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m playwright install
```

To install only Chromium, use `python -m playwright install chromium`.

### 4. Configure the environment

The `--env` option selects a YAML configuration from `resources/configs/`. For example, `--env=qa` selects the QA configuration. Ensure its `base_url` points to the intended practice application. Review other environment settings before executing against them.

### 5. Install Allure CLI (optional for running tests)

```powershell
java -version
node -v
npm -v
npm install -g allure-commandline@2.46.2
allure --version
```

Ensure Java and Allure CLI are available on `PATH`. If `JAVA_HOME` is set, it should point to the Java installation root, not its `bin` directory.

## Running tests

Run commands from the repository root so that relative report and artifact paths are consistent.

### Full suite and targeted execution

```powershell
# Full Chromium suite
python -m pytest -v --env=qa --browser chromium

# Login scenarios
python -m pytest tests/test_login.py -v --env=qa --browser chromium

# Data validation (no browser required)
python -m pytest tests/test_data_driven.py -v

# Bulk file workflows
python -m pytest tests/test_bulk_upload.py -v --env=qa --browser chromium

# Specific parameterized scenario
python -m pytest tests/test_form_validation.py -k 'TC003' -v --env=qa --browser chromium

# Rerun the last failures (based on the local PyTest cache)
python -m pytest --lf -v --env=qa --browser chromium
```

### Markers and parallel execution

```powershell
# Run tests marked as data-driven or bulk upload
python -m pytest -m data_driven -v --env=qa --browser chromium
python -m pytest -m bulk_upload -v --env=qa --browser chromium

# Two worker processes
python -m pytest -n 2 -v --env=qa --browser chromium

# List registered markers or collected test cases
python -m pytest --markers
python -m pytest --collect-only -q
```

`-n 2` uses two pytest-xdist worker processes. `-n 0` disables distributed execution. Choose worker count based on machine resources and application capacity.

### Cross-browser execution

```powershell
python -m pytest tests/test_login.py -n 2 -v --env=qa --browser chromium --browser firefox --browser webkit
```

The two login scenarios are executed once per browser engine (six executions). Data-only tests do not use browser fixtures and do not need to be repeated per browser.

## Data-driven testing and bulk file validation

### Test data and validation rules

The sample employee datasets contain synthetic records and expected outcomes. The CSV reader uses Python's `csv.DictReader`; the Excel readers demonstrate Pandas and openpyxl. Pandas reads identifiers and other fields as strings to preserve their representation, with missing values handled explicitly. The validator normalizes missing values before evaluating business rules.

| Field or rule   | Example validation                                           |
| --------------- | ------------------------------------------------------------ |
| Employee ID     | Required; duplicates rejected during dataset validation      |
| Name            | Required                                                     |
| Age             | Integer between 18 and 60, inclusive                         |
| Email           | Required, basic email-format validation                      |
| Expected status | Compare local validation outcome with the expected test data |

`@pytest.mark.parametrize` creates an independent test case for every data row, rather than validating all rows inside one test. Both the CSV and Excel datasets contain six records, yielding twelve data-only test cases. Registration cases use external data and unique generated usernames.

### Bulk file workflow

1. Copy a synthetic CSV or XLSX input to a temporary location with a unique filename.
2. Upload the file through the practice application.
3. Navigate to the download page and locate the uploaded file.
4. Capture Playwright's download event and save the file to a test-specific temporary path.
5. Compare original and downloaded bytes to verify integrity.
6. Read the downloaded records with Pandas and apply local business rules.
7. Assert total, successful and rejected record counts and compare per-record outcomes.

The sample dataset contains six records: three expected successes and three expected rejections. These are **local validation results**, not server-generated employee processing or rejection results. The practice application provides generic file upload/download capabilities.

## Reporting and debugging

### Generate HTML, Allure and JUnit results together

```powershell
python -m pytest -n 2 -v --env=qa --browser chromium --alluredir=reports/allure-results --clean-alluredir --junitxml=reports/junit.xml
```

The existing PyTest configuration produces a self-contained HTML summary and execution logs. Open the HTML report locally with `Invoke-Item reports/report.html`.

### Generate and view Allure Report

```powershell
# Temporary report and local server
allure serve reports/allure-results

# Persistent report (alternative)
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

### Inspect a Playwright trace

```powershell
python -m playwright show-trace "artifacts/<failure-trace>.zip"
```

Replace `<failure-trace>` with the actual trace filename. Trace Viewer helps inspect action timelines, DOM snapshots and network activity.

| Output                   | Location / format                           |
| ------------------------ | ------------------------------------------- |
| PyTest HTML summary      | `reports/report.html`                       |
| Execution log            | `reports/pytest.log`                        |
| JUnit XML                | `reports/junit.xml` (when requested)        |
| Allure raw results       | `reports/allure-results/` (when requested)  |
| Generated Allure report  | `reports/allure-report/` (after generation) |
| Browser failure evidence | `artifacts/` and Allure attachments         |

Failure evidence includes screenshots, recorded videos, trace archives, logs and assertion details when the corresponding capture succeeds. The raw Allure results folder is cleaned by `--clean-alluredir`; historical trends are not configured. HTML links to local video and trace files may require access to the original artifact paths. Allure attachments are the preferred portable failure evidence.

## CI/CD integration

The repository contains two CI configurations. Both use Windows execution environments and run PyTest with configurable environment, browser and worker count. Reports are collected even when tests fail, preserving the actual test result rather than masking failures.

```mermaid
flowchart LR
    A[Git push / manual / schedule] --> B[Jenkins or GitHub Actions]
    B --> C[Checkout source]
    C --> D[Install Python dependencies and browser]
    D --> E[Execute PyTest]
    E --> F[Generate reports]
    F --> G[Publish or archive artifacts]
```

### GitHub Actions

Workflow: [`.github/workflows/playwright.yml`](.github/workflows/playwright.yml)

- Triggers: push, pull request, manual workflow dispatch and daily schedule.
- Manual inputs: test environment, browser and number of workers.
- Installs Python, Java, Node.js, Python dependencies, the selected browser and Allure CLI.
- Generates HTML, Allure and JUnit results; uploads report and browser artifacts even on test failure.
- The configured cron `30 20 * * *` corresponds to 02:00 IST the following day (20:30 UTC); scheduled runs may be delayed by GitHub.

To run manually, open the repository's **Actions** tab, select **Python Playwright Tests**, choose **Run workflow**, and select the inputs. The workflow must be present on the default branch. After completion, download the execution artifact from the run summary. Allure report files are downloadable; they are not automatically hosted as a website.

### Jenkins

Pipeline: [`Jenkinsfile`](Jenkinsfile)

- Declarative pipeline with checkout, Python virtual environment, dependency and browser setup, test execution and post-build reporting.
- Parameterized environment, browser and parallel worker count.
- Scheduled daily regression using `H 2 * * *` (hashed minute during the 02:00 hour in the Jenkins schedule's time zone).
- Publishes JUnit and HTML report output; attempts Allure generation and archives reports and failure evidence.

To configure a pipeline job, select **Pipeline script from SCM**, choose Git, enter the repository URL, select the `main` branch and set the script path to `Jenkinsfile`. Use a Windows agent with Python, compatible Java and Allure CLI on its PATH. Install the Pipeline, Git, JUnit and HTML Publisher plugins as appropriate. Trigger a build and inspect the console output, test results and archived artifacts. Allure rendering through HTML Publisher depends on Jenkins configuration; the archived report is an alternative.

**CI verification status:** Jenkins and GitHub Actions configurations are implemented; live pipeline runs have not yet been verified. Azure DevOps is outside the current project scope.

## Verified Execution Results

Latest successful CI/CD execution on **28 November 2026 (IST)**:

| Metric                         | Result                       |
| ------------------------------ | ---------------------------- |
| Total automated tests          | 30                           |
| Passed                         | 29                           |
| Expected failures (XFAIL)      | 1                            |
| Unexpected failures            | 0                            |
| Allure pass rate               | 100% (excluding XFAIL)       |
| Regression execution duration  | 18.919 seconds               |
| Parallel workers               | 2                            |
| Cross-browser login tests      | 6/6 Passed                   |
| Supported browsers             | Chromium, Firefox and WebKit |
| CSV upload and download        | Passed                       |
| Excel upload and download      | Passed                       |
| File integrity validation      | Passed                       |
| GitHub Actions pipeline        | SUCCESS                      |
| Jenkins pipeline               | SUCCESS                      |
| HTML, Allure and JUnit reports | Verified                     |

### Known Failure Management

- Strict XFAIL handling for the known TC003 username validation issue.
- Network interception to reduce third-party advertisement-related download failures.
- Automatic failure evidence collection with screenshots, videos, traces and logs.

## CI/CD Execution Evidence

### GitHub Actions - Successful Pipeline

![GitHub Actions](docs/screenshots/github-actions.png)

### Jenkins - Successful Pipeline

![Jenkins Pipeline](docs/screenshots/jenkins-pipeline.png)

### Allure Report

![Allure Report](docs/screenshots/allure-report.png)

### PyTest HTML Report

![PyTest HTML Report](docs/screenshots/pytest-html-report.png)

### Test coverage breakdown

| Module                       | Chromium test cases |
| ---------------------------- | ------------------: |
| Login                        |                   2 |
| Registration                 |                   1 |
| Form validation              |                  13 |
| CSV employee validation      |                   6 |
| Excel employee validation    |                   6 |
| Bulk CSV and Excel workflows |                   2 |
| **Total**                    |              **30** |

These figures are historical local results, not a guarantee of future runs or proof of production reliability. Cross-browser verification covers login tests, not every regression scenario.

## Known issues and limitations

- **TC003 — uppercase username validation:** The test expects an uppercase-containing username to be rejected based on the displayed validation rule, but registration previously succeeded. The rule and possible username normalization require confirmation. The assertion remains unchanged pending investigation. The latest regression has one failure consistent with this issue; confirm the specific failed case in the detailed report.
- **Intermittent Excel download timeout:** One parallel run timed out waiting for a download event. The page URL contained `#google_vignette`, suggesting a possible advertising interstitial. A subsequent isolated run passed. Root cause is not confirmed; the public practice site may introduce external variability.
- **Bulk processing scope:** Employee-level validations are performed locally on downloaded data; server-side employee import, rejection reports and database persistence are not covered.
- **CI status:** Pipeline files exist, but successful remote execution and report publishing are pending verification. A known test failure may correctly make a CI build fail.
- **Reporting scope:** Allure history, environment metadata and executor metadata are not yet configured. Failure evidence may be limited for failures that occur after browser cleanup.

## Security and maintenance

- Use only synthetic data and authorized test environments. Uploaded files on a public practice site may be accessible to others.
- Never commit real credentials, API tokens, personal data, browser authentication state, or confidential client configurations. Use environment variables or CI secret stores for sensitive values when needed.
- Generated reports, traces and recordings can include sensitive content; review them before publishing. Keep generated artifacts out of source control, except deliberately reviewed and sanitized portfolio screenshots.
- Review `requirements.txt` and update dependencies deliberately. Keep browser binaries aligned with the installed Playwright version.
- Use unique test data and cleanup mechanisms where the application supports them. Public-site registration or upload records may persist outside local test cleanup.
- Preserve genuine failures and investigate root causes; do not change assertions solely to obtain a passing build.

## Planned enhancements

- Verify live Jenkins and GitHub Actions execution and add reviewed CI evidence.
- Add structured Allure feature/story labels and historical trend tracking.
- Extend cross-browser regression and standalone file download coverage.
- Investigate the intermittent download timeout and clarify the uppercase username rule.
- Extend bulk testing with a controlled application that supports actual server-side business validation.

## Author

**Anshul Kamboj** — QA Automation / SDET Portfolio

[GitHub profile](https://github.com/Anshulkamboj)
