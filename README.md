# Upwork Job Search Triage

Small CLI for turning the noisy Upwork "Best Matches" feed into a shortlist.

What it does:
- reads your live Upwork `bestMatchJobsFeed.retrieve` browser request
- scores jobs across three modes:
  - `tech`
  - `business`
  - `excel`
- highlights jobs already marked as applied by Upwork
- shows a cross-mode shortlist first, then detailed mode buckets

## Why this exists

Most Upwork job tools stop at scraping. This one is meant to help with the workflow after discovery:
- triage
- prioritization
- mode-based filtering
- faster proposal selection

## Setup

This tool does **not** ship with any Upwork credentials.

1. Log into Upwork in your browser.
2. Open DevTools > Network.
3. Find the request named `bestMatchJobsFeed.retrieve`.
4. Copy it as **cURL (bash)**.
5. Paste it into `upwork_best_matches.curl` in this folder.

The file is ignored by Git and should never be committed.

## Usage

```bash
python3 upwork_job_search.py
python3 upwork_job_search.py --mode tech
python3 upwork_job_search.py --mode business
python3 upwork_job_search.py --mode excel
```

If your auth expires, replace `upwork_best_matches.curl` with a fresh browser-exported cURL.

## Modes

- `tech`
  - Python, APIs, automation, AI workflows, bots, pipelines
- `business`
  - translation, proofreading, research, multilingual/admin support
- `excel`
  - spreadsheets, dashboards, reconciliation, ops/reporting work

## Notes

- Upwork can return HTML/Cloudflare challenges instead of JSON. That usually means your copied cURL is stale.
- This tool intentionally keeps a human in the loop for proposal quality and client judgment.

