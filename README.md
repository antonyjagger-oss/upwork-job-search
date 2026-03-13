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
2. Open the **Best Matches** page:
   - `https://www.upwork.com/nx/find-work/best-matches`
3. Open browser developer tools:
   - Chrome / Edge: `F12` or `Ctrl+Shift+I`
4. Click the **Network** tab.
5. Reload the Best Matches page so the requests appear.
6. In the Network tab, use the filter box and search for:
   - `graphql`
7. Look for the request named:
   - `bestMatchJobsFeed.retrieve`
8. Click that request once to confirm it is the right one.
   - It should be a GraphQL request to Upwork's API.
   - If you look at the request URL or preview, it should clearly relate to the best matches feed.
9. Right-click the request in the Network list.
10. Choose:
   - **Copy** → **Copy as cURL (bash)**
11. Paste that full command into `upwork_best_matches.curl` in this folder.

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

## Detailed auth-refresh walkthrough

If the tool stops working, you usually just need to refresh the local cURL file.

### Step 1: go to the correct Upwork page

Open:

- `https://www.upwork.com/nx/find-work/best-matches`

Make sure you are fully logged in and can see your normal Best Matches feed.

### Step 2: open the browser Network tab

In Chrome or Edge:

- press `F12`
- or press `Ctrl+Shift+I`

Then click:

- `Network`

### Step 3: reload the page

Reload the Best Matches page while the Network tab is open.

This matters because the request list often only shows traffic captured after DevTools was opened.

### Step 4: filter the request list

Use one of these approaches:

- click the `Fetch/XHR` filter if your browser shows it
- type `graphql` in the filter box

You are trying to narrow the list to API calls rather than images, fonts, and page assets.

### Step 5: find the right request

Look for the request named:

- `bestMatchJobsFeed.retrieve`

That is the one this tool expects.

Do **not** copy a random page asset, JavaScript file, or unrelated GraphQL request.

### Step 6: copy the request as cURL

Right-click the `bestMatchJobsFeed.retrieve` row and choose:

- `Copy`
- `Copy as cURL (bash)`

### Step 7: save it locally

Paste the full copied command into:

- `upwork_best_matches.curl`

It should look like a long `curl 'https://www.upwork.com/api/graphql/...` command with lots of headers and cookies.

### Step 8: run the tool again

```bash
python3 upwork_job_search.py
```

If the request is fresh, the tool should return jobs again.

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

- `I can’t find bestMatchJobsFeed.retrieve`
  - make sure you are on the Best Matches page, not a single job page
  - reload the page with DevTools already open
  - filter for `graphql` or `Fetch/XHR`
  - scroll through the request list more carefully; there may be multiple GraphQL calls

- `I copied the wrong thing`
  - the file should contain one long `curl ...` command
  - not raw JSON
  - not headers pasted separately
  - not browser console output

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
