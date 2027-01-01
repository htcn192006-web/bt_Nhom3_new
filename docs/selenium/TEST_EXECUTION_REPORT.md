# Test execution report — Bài 2

## Baseline and scope

Expected results follow the supplied SRS `ktpm/SRS_BAI_2_DangNhap_GiayXacNhan.docx`. The suite covers LG01–LG07, CE01–CE07 and GN01–GN03. Parameterized tests create multiple pytest items for boundary values and submission combinations; the exact collection count is recorded below.

## Results in this workspace

| Status | Count | Meaning |
|---|---:|---|
| PASSED | 0 | No SRS scenario was executed against the app. |
| FAILED | 0 | No E2E assertion ran; this is not evidence of conformance. |
| SKIPPED | 0 | Collection does not execute or skip scenarios. |
| ERROR / environment | 0 | No app test run was attempted. |
| NOT RUN | 47 | All collected parameterized items remain unexecuted due missing Laravel runtime prerequisites. |

**Validation performed:** `python -m pytest --collect-only -q` collected 47 items (Python 3.14.0, pytest 9.2.0, Selenium 4.55.0); `python -m compileall -q selenium/config selenium/pages selenium/tests`; `php -l config/selenium.php` and `php -l database/seeders/SeleniumTestSeeder.php`; `git diff --check`; Chrome/WebDriver opened `about:blank` and exited cleanly. These checks validate collection, syntax and browser startup only, not SRS behavior.

**E2E blocker:** this workspace lacks `vendor/` and root `.env`; `http://127.0.0.1:8000/login` is unavailable. No dedicated local test database or seeded synthetic users are configured. Do not create credentials, migrate, or seed against the application’s shared/default database to force a run. Chrome/WebDriver startup alone is not scenario execution.

**Repository automation safeguard:** `.github/workflows/auto-pr.yml` requests auto-merge after a successful `Regression` workflow. Because this follow-up must remain unmerged, no success-triggering remote Regression run was initiated; the PR will be kept as a draft. Local checks above are not a substitute for CI or E2E.

## Interpretation / remaining verification

- For SRS reference behavior, configure `LAB_DEFECT_PACK=reference` in a local-only root `.env`. The checked-in `.env.example` selects the `classroom` pack; where its relevant defect switches are active, LG05 and the CE02 boundaries for 9-character `other_purpose`/quantity 6 should fail against the SRS by design. Do not change Expected Result to make those tests pass.
- CE04 Selenium coverage verifies a sequential duplicate only. The SRS also requires protection under concurrent submission; that guarantee remains unverified by this suite.
- Record actual run date, app revision, Python/Selenium/Chrome/ChromeDriver versions, base URL without credentials, PASSED/FAILED/SKIPPED/ERROR/NOT RUN counts and safe evidence locations after a controlled run.
- Do not store passwords, session cookies, tokens, personal records, raw page source or unreviewed screenshots in reports/evidence.
