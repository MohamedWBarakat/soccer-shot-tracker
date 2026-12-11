# Verification

Checked on December 11, 2026 with Python 3.12.

## Automated tests

`python -m unittest -v`: **5 tests passed**.

## Run and interaction checks

- Live HTTP checks: demonstration data remains separate from personal records and CSV export.
- JavaScript DOM check: a personal session attempt is saved and the export points to personal records.
- python shots.py add and python shots.py chart: verified the command-line recording and chart workflow with a temporary local CSV.

Interface interactions were checked with a JavaScript DOM runtime against the actual pages and running APIs. This checks controls and application logic; it does not establish native browser layout or rendering.
