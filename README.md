# Remote HealthAI Role Matcher

[![Tests](https://github.com/arapkirui513-hub/remote-healthai-role-matcher/actions/workflows/python-app.yml/badge.svg)](https://github.com/arapkirui513-hub/remote-healthai-role-matcher/actions/workflows/python-app.yml)

**A Python automation pipeline that finds, scores, and prioritizes remote healthcare AI, clinical workflow, product, and data roles.**

This project turns a noisy remote job search into a structured decision workflow. It collects jobs from multiple remote job sources, standardizes the listings, scores them against a healthcare AI/product systems profile, exports recruiter-readable CSVs and syncs priority views to Google Sheets for structured daily review.

## Why This Matters

Remote healthcare AI roles are spread across many job boards and are difficult to compare manually. Relevant roles may use different language: clinical operations, workflow automation, AI product, data analytics, EHR systems, implementation, or digital health.

This project solves that by creating a repeatable pipeline that:

- monitors multiple remote job sources
- identifies roles aligned with healthcare, AI, clinical workflow, product, data, and remote work
- ranks opportunities by fit and freshness
- separates urgent applications from lower-priority listings
- produces clear CSV and Google Sheets outputs for daily review

For recruiters and hiring teams, the project demonstrates practical workflow automation, data processing, product thinking, and domain-specific prioritization in healthcare AI operations.

## Features

- Aggregates remote healthcare, health-tech, and AI job opportunities from multiple sources
- Scores roles using healthcare AI relevance criteria
- Produces ranked shortlists and application-ready recommendations
- Exports results automatically to Google Sheets
- Fault-tolerant multi-source scraping with automatic HTTP retry logic
- Modular pipeline architecture for maintainability and extension

## What It Does

The pipeline performs the full job-intelligence workflow:

```text
collect -> clean -> classify -> score -> prioritize -> summarize -> export
```

| Stage | What Happens |
|---|---|
| Collect | Pulls remote job listings from several public sources |
| Clean | Normalizes titles, companies, descriptions, dates, locations, and URLs |
| Classify | Groups roles into product, data/analytics, AI/ML, workflow/operations, healthcare systems, or general remote roles |
| Score | Applies weighted fit scoring for healthcare AI, clinical workflow, product, data, and remote relevance |
| Prioritize | Creates shortlists, application-ready lists, and top-priority roles |
| Summarize | Generates source-level and company-level summary files |
| Export | Writes CSV outputs and syncs selected views to Google Sheets |

## Job Sources

The scraper currently collects from:

- Remote OK
- Remotive
- We Work Remotely
- Himalayas
- Jobicy
- RemoteJobs.org

Each source has a different data format. The scraper converts them into one shared structure before scoring:

```text
title, company, source, location, description, posted_date, url
```

## Scoring Logic

The scoring system is tuned for roles at the intersection of:

- healthcare and clinical systems
- AI, machine learning, analytics, and data
- clinical workflow and operations
- product management and product systems
- remote-friendly work

It gives extra weight to roles that combine multiple target areas, such as healthcare plus AI, healthcare plus workflow, or healthcare plus product. It also accounts for posting freshness and applies penalties for signals such as hybrid, onsite, or in-office requirements.

The result is a practical ranking system that surfaces roles worth acting on first rather than simply listing every scraped job.

## Key Outputs

| File | Purpose |
|---|---|
| `remote_jobs_multisource_scored.csv` | Full processed dataset with scores and classifications |
| `remote_jobs_multisource_shortlist.csv` | Roles meeting the shortlist score threshold |
| `remote_jobs_apply_today.csv` | Strong-fit roles that should be reviewed quickly |
| `remote_jobs_top_priority.csv` | Highest-priority opportunities for immediate action |
| `source_count_summary.csv` | Count of jobs by source |
| `company_intelligence_summary.csv` | Count of jobs by company |

Selected CSVs are also exported into Google Sheets tabs:

- Top Priority
- Apply Today
- Shortlist
- Source Summary
- Company Intelligence

## Pipeline Results

The pipeline processes live job listings from multiple remote sources and generates:

- Scored job listings
- Prioritized shortlists
- Application-ready job queues
- Top-priority recommendations
- Source summary reports
- Company intelligence summaries

Because the pipeline operates on live job data, the number of jobs processed changes with each execution.

## Project Structure

| File or Folder | Role |
|---|---|
| `scraper.py` | Main scraping, classification, scoring, CSV export, and pipeline orchestration script |
| `export_to_sheets.py` | Reads selected CSVs and updates Google Sheets worksheets |
| `requirements.txt` | Python dependencies |
| `.github/workflows/python-app.yml` | GitHub Actions syntax check for the Python scraper |
| `screenshots/` | Visual evidence of terminal output, Google Sheets export, and generated CSV outputs. |
| `*.csv` | Generated pipeline outputs |

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.11 |
| Scraping | `requests`, `BeautifulSoup4` |
| Data Processing | `pandas` |
| Google Sheets | `gspread`, `google-auth` |
| Automation | Script-based workflow, suitable for scheduled runs |
| CI | GitHub Actions |

## Screenshots

### Pipeline Terminal Output

![Pipeline Terminal Output](screenshots/pipeline-terminal-output.png)

### Google Sheets Export

![Google Sheets Export](screenshots/google-sheets-export.png)

### Top Priority Dataset

![Top Priority CSV](screenshots/top-priority-csv.png)

## How to Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/arapkirui513-hub/remote-healthai-role-matcher.git
cd remote-healthai-role-matcher
```

### 2. Create a Python Environment

Using `venv`:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Or using Conda:

```bash
conda create -n healthai-matcher python=3.11
conda activate healthai-matcher
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Integrations

For Google Sheets export, place a valid service account credential file in the project root:

```text
google_credentials.json
```

The exporter opens or creates a spreadsheet named:

```text
Remote Role Finder
```

A sheet the service account creates is only visible to that service account. To have a new sheet shared with your own Google account, copy `.env.example` to `.env` and set:

```text
GOOGLE_SHEET_SHARE_EMAIL=you@example.com
```

If it is not set, the export still runs and prints a reminder instead of sharing.

### 5. Run the Pipeline

```bash
python scraper.py
```

The main script scrapes jobs, scores and prioritizes opportunities, writes CSV outputs, and exports selected files to Google Sheets.

To re-run only the Google Sheets export, using the CSV files from the last pipeline run:

```bash
python export_to_sheets.py
```

It needs `google_credentials.json` (step 4). Any CSV that is missing is skipped with a message, and the other tabs are still exported.

## Tests

59 unit tests cover the pipeline without touching the network or Google Sheets. Job-board responses are faked and CSV outputs are written to a temporary folder.

```bash
pip install -r requirements-dev.txt
pytest
```

They cover:

- **Text utilities:** whitespace and HTML cleanup, duplicate detection that ignores case and punctuation, and the response shapes the job boards return
- **Freshness:** posting age from ISO and RSS-style dates, invalid or future dates, and the 3, 7 and 14-day thresholds for freshness and urgency
- **Scoring:** whole-word term matching, combination bonuses, the 55-point cap for roles without healthcare terms, the softer on-site penalty for remote roles, the 0 to 100 range, role categories and fit thresholds
- **Processing:** every output file, the 40-point shortlist and 60-point application-ready filters, urgency ordering and the 30-role top-priority limit
- **Job sources:** field mapping for all six job boards, deduplication, and one failed source or search term not stopping the rest

CI runs them on every push to `main` and every pull request.

## What This Demonstrates

This project demonstrates:

- multi-source data collection
- data cleaning and CSV generation
- domain-specific scoring logic
- prioritization of healthcare AI opportunities
- Google Sheets integration for operational review
- end-to-end pipeline automation
- product and systems thinking

It is designed as a portfolio project for healthcare AI operations, product systems, clinical workflow automation, and data workflow roles.

## Future Improvements

- Move credentials fully into environment variables
- Add stronger cross-source duplicate detection
- Add historical tracking of companies and repeated postings
- Add salary extraction and normalization
- Add dashboard views for trends and application status

## Reliability

The scraper uses a shared HTTP session with configurable retry logic and exponential backoff. Individual source failures are isolated so one unavailable job board does not interrupt the overall pipeline.

## Author

**Kevin Kirui**

Healthcare AI Product Systems Specialist. I build backend systems, data pipelines and AI workflows for healthcare operations.

- LinkedIn: https://www.linkedin.com/in/kevin-kirui-ba9593275/
- Portfolio: https://kevinkirui.engineer/
- Email: arapkirui513@gmail.com
