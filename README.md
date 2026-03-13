# Upwork Job Search Triage

Small CLI for turning Upwork's noisy "Best Matches" feed into a shortlist you can actually work from.

What it does:
- reads your live Upwork `bestMatchJobsFeed.retrieve` browser request
- scores jobs across three modes:
  - `tech`
  - `business`
  - `excel`
- highlights jobs already marked as applied by Upwork
- shows a cross-mode shortlist first, then detailed mode buckets
- keeps a human in the loop for the actual decision-making

## Why this exists

Most Upwork job tools stop at scraping. This one is meant to help with the workflow after discovery:
- triage
- prioritization
- mode-based filtering
- faster proposal selection

The goal is not "apply to everything." The goal is to make the feed usable.

## Requirements

- Python 3
- a logged-in Upwork browser session
- ability to copy a request from browser DevTools

No external Python packages are required.

## Setup

This tool does **not** ship with any Upwork credentials.

1. Log into Upwork in your browser.
2. Open DevTools > Network.
3. Find the request named `bestMatchJobsFeed.retrieve`.
4. Copy it as **cURL (bash)**.
5. Paste it into `upwork_best_matches.curl` in this folder.

The file is ignored by Git and should never be committed.

If you are just testing the repo structure, there is also a placeholder:

- `upwork_best_matches.curl.example`

That file is only a reference and will not work as-is.

## Quick start

```bash
git clone https://github.com/antonyjagger-oss/upwork-job-search.git
cd upwork-job-search
cp upwork_best_matches.curl.example upwork_best_matches.curl
# replace the placeholder with a real Upwork browser cURL
python3 upwork_job_search.py
```

## Usage

Default view:

```bash
python3 upwork_job_search.py
```

This shows:
- a cross-mode shortlist
- the full mixed list
- separate `tech`, `business`, and `excel` sections

Mode-specific views:

```bash
python3 upwork_job_search.py --mode tech
python3 upwork_job_search.py --mode business
python3 upwork_job_search.py --mode excel
```

Optional custom cURL path:

```bash
python3 upwork_job_search.py --curl-file /path/to/upwork_best_matches.curl
```

If auth expires, replace `upwork_best_matches.curl` with a fresh browser-exported cURL.

## Modes

- `tech`
  - Python, APIs, automation, AI workflows, bots, pipelines
- `business`
  - translation, proofreading, research, multilingual/admin support
- `excel`
  - spreadsheets, dashboards, reconciliation, ops/reporting work

## Example workflow

1. Pull the latest best matches from your logged-in browser session.
2. Review the cross-mode shortlist.
3. Open the strongest candidates by mode.
4. Ignore low-signal matches even if they appear in the feed.
5. Use a separate proposal-writing workflow for the jobs worth applying to.

## Troubleshooting

- `Raw cURL returned HTML instead of JSON`
  - your copied request is stale or Cloudflare challenged it
  - refresh the cURL from DevTools and try again

- `No results returned`
  - the cURL may be invalid
  - the browser session may have expired
  - the request may not be the correct `bestMatchJobsFeed.retrieve` call

- `Already applied` does not appear on jobs you know you applied to
  - Upwork is the source of truth for that flag
  - if Upwork is not marking it in the response, this tool will not invent it

## Security

- never commit `upwork_best_matches.curl`
- treat the copied cURL like a password
- it contains live session material and should stay local

## Notes

- Upwork can return HTML/Cloudflare challenges instead of JSON. That usually means your copied cURL is stale.
- The mode scores are heuristics, not ground truth.
- The default shortlist is meant to save time, not replace judgment.
- This tool intentionally keeps a human in the loop for proposal quality and client judgment.
