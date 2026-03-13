#!/usr/bin/env python3
"""
Upwork Best Matches triage tool.

Auth model:
1. In a logged-in browser session, open DevTools > Network.
2. Find `bestMatchJobsFeed.retrieve`.
3. Copy as cURL (bash).
4. Paste it into `upwork_best_matches.curl` next to this script.
5. Run this tool.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path


HIGH_VALUE = [
    "python", "automation", "pipeline", "api", "sql", "sqlite", "telegram",
    "bot", "blockchain", "validator", "node", "data", "analytics", "scraping",
    "shopify", "woocommerce", "ecommerce", "multilingual", "spanish", "swedish",
    "finance", "trading", "sports", "betting", "signal", "quant", "linux",
    "bash", "script", "integration", "etl", "dashboard", "fetch", "websocket",
    "monitoring", "alert", "machine learning", "ml", "predictive", "excel",
    "reporting", "business intelligence", "bi",
]

MODE_KEYWORDS = {
    "tech": [
        "python", "automation", "pipeline", "api", "sql", "sqlite", "telegram",
        "bot", "node", "data", "analytics", "scraping", "shopify", "woocommerce",
        "ecommerce", "finance", "trading", "sports", "betting", "signal", "quant",
        "linux", "bash", "script", "integration", "etl", "dashboard", "websocket",
        "monitoring", "alert", "machine learning", "ml", "predictive", "openclaw",
        "claude", "gemini", "ai agent", "workflow automation",
    ],
    "business": [
        "translation", "translate", "proofreading", "proofread", "editing",
        "copywriting", "business writing", "market research",
        "virtual assistance", "administrative support", "admin support",
        "customer support", "customer service", "phone support", "multilingual",
        "spanish", "swedish", "nordic", "report writing", "transcription",
    ],
    "excel": [
        "excel", "google sheets", "spreadsheets", "spreadsheet", "dashboard",
        "reporting", "reports", "reconciliation", "reconcile", "cleanup",
        "data cleanup", "data entry", "formulas", "formula", "pivot",
        "vlookup", "xlookup", "macros", "vba", "csv", "ops", "operations",
        "inventory", "tracking", "business intelligence", "bi",
    ],
}

BUSINESS_STRONG = [
    "translation", "translate", "proofreading", "proofread", "copywriting",
    "business writing", "market research", "virtual assistance",
    "administrative support", "admin support", "customer support",
    "customer service", "phone support", "multilingual", "spanish",
    "swedish", "nordic", "transcription",
]

BUSINESS_SECONDARY = [
    "editing", "research", "report writing", "summaries",
    "lead generation", "outbound sales", "sales support",
]

TECH_PENALTY_TERMS = [
    "python", "api", "automation", "machine learning", "ml", "ai agent",
    "etl", "data engineer", "openclaw", "docker", "shopify", "scraping",
    "workflow automation", "backend ai engineer",
]

AVOID = ["data entry", "copy paste", "per article", "content mill", "native english only"]
DEFAULT_CURL_FILE = Path(__file__).with_name("upwork_best_matches.curl")


def fetch_best_matches(curl_file: Path):
    if not curl_file.exists():
        print(f"\n  ✗ Missing {curl_file.name}. Copy a fresh browser cURL into this file.")
        return [], {}

    curl_text = curl_file.read_text(encoding="utf-8").strip()
    if not curl_text:
        print(f"\n  ✗ {curl_file.name} is empty.")
        return [], {}

    try:
        proc = subprocess.run(
            ["bash", "-lc", curl_text],
            capture_output=True,
            text=True,
            timeout=45,
        )
    except Exception as exc:
        print(f"\n  ✗ Failed to execute cURL: {exc}")
        return [], {}

    if proc.returncode != 0:
        err = (proc.stderr or "").strip() or "curl failed"
        print(f"\n  ✗ Raw cURL failed: {err}")
        return [], {}

    raw = proc.stdout.strip()
    if not raw:
        print("\n  ✗ Empty response from Upwork.")
        return [], {}

    if raw.startswith("<!DOCTYPE html") or raw.startswith("<html"):
        print(f"\n  ✗ Raw cURL returned HTML instead of JSON. Refresh {curl_file.name} from DevTools.")
        return [], {}

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        snippet = raw[:180].replace("\n", " ")
        print(f"\n  ✗ Raw cURL did not return JSON. First bytes: {snippet}")
        return [], {}

    if data.get("errors"):
        msg = data["errors"][0].get("message", "GraphQL error")
        print(f"\n  ✗ GQL errors: {msg}")
        return [], {}

    results = (data.get("data") or {}).get("bestMatchJobsFeed", {}).get("results", [])
    paging = (data.get("data") or {}).get("bestMatchJobsFeed", {}).get("paging", {})
    return results, paging


def _job_text(job):
    return (
        (job.get("title") or "") + " " +
        (job.get("description") or "") + " " +
        " ".join(s.get("prefLabel", "") for s in (job.get("skills") or [])) + " " +
        " ".join(a.get("prettyName", "") for a in (job.get("attrs") or []))
    ).lower()


def score(job):
    text = _job_text(job)
    if any(a in text for a in AVOID):
        return 0, []
    matched = [kw for kw in HIGH_VALUE if kw in text]
    return min(100, len(matched) * 7), matched


def score_for_mode(job, mode):
    text = _job_text(job)
    if any(a in text for a in AVOID):
        return 0, []

    if mode != "business":
        keywords = MODE_KEYWORDS[mode]
        matched = [kw for kw in keywords if kw in text]
        return min(100, len(matched) * 9), matched

    title_text = (job.get("title") or "").lower()
    skills_text = " ".join(s.get("prefLabel", "") for s in (job.get("skills") or [])).lower()

    strong = [kw for kw in BUSINESS_STRONG if kw in text]
    secondary = [kw for kw in BUSINESS_SECONDARY if kw in text]
    matched = strong + [kw for kw in secondary if kw not in strong]

    title_or_skills_hit = any(kw in title_text or kw in skills_text for kw in BUSINESS_STRONG)
    if not strong and len(secondary) < 2:
        return 0, []
    if not title_or_skills_hit and len(strong) < 2:
        return 0, []

    score_value = len(strong) * 18 + len(secondary) * 6
    tech_hits = sum(1 for kw in TECH_PENALTY_TERMS if kw in text)
    if tech_hits >= 3 and len(strong) < 2:
        score_value = max(0, score_value - 30)

    return min(100, score_value), matched


def fmt_budget(job):
    hb = job.get("hourlyBudget") or {}
    amt = job.get("amount") or {}
    if hb.get("min"):
        return f"${hb['min']}–${hb['max']}/hr"
    if amt.get("amount"):
        return f"${amt['amount']} fixed ({amt.get('currencyCode', '')})"
    return "Budget undisclosed"


def fmt_client(job):
    client = job.get("client") or {}
    spent = client.get("totalSpent", 0)
    verified = "✓ Payment verified" if client.get("paymentVerificationStatus") == "VERIFIED" else "✗ Unverified"
    country = (client.get("location") or {}).get("country", "?")
    hires = client.get("totalHires", 0)
    feedback = round(client.get("totalFeedback") or 0, 1)
    spent_str = f"${spent:,.0f} spent" if spent else "No spend history"
    return f"{verified} | {country} | {hires} hires | {spent_str} | ★{feedback}"


def print_job_card(rank, s, matched, job):
    tier_map = {
        1: "Entry",
        2: "Intermediate",
        3: "Expert",
        "EXPERT": "Expert",
        "INTERMEDIATE": "Intermediate",
        "ENTRY_LEVEL": "Entry",
    }
    cipher = job.get("ciphertext", "")
    created = (job.get("createdOn") or "")[:10]
    tier = tier_map.get(job.get("tier"), job.get("tierLabel", "?"))
    proposals = job.get("proposalsTier", "?")
    connects = job.get("connectPrice", "?")
    skills = [sk.get("prefLabel", "") for sk in (job.get("skills") or [])[:6]]
    applied = " [ALREADY APPLIED]" if job.get("isApplied") else ""
    tags = (job.get("annotations") or {}).get("tags", [])

    score_bar = "█" * (s // 10) + "░" * (10 - s // 10)
    print(f"\n{'─' * 65}")
    print(f"  #{rank}  [{score_bar}] {s}/100{applied}")
    print(f"  {job.get('title', 'No title')}")
    print(f"  {fmt_budget(job)}  |  {tier}  |  Posted: {created}")
    print(f"  Proposals: {proposals}  |  Connects cost: {connects}")
    print(f"  {fmt_client(job)}")
    if skills:
        print(f"  Skills: {', '.join(skills)}")
    if matched:
        print(f"  Matched: {', '.join(matched[:8])}")
    if tags:
        print(f"  Tags: {', '.join(str(t) for t in tags[:4])}")
    print(f"  https://www.upwork.com/jobs/{cipher}")


def print_mode_section(name, scored, limit=8):
    label = {
        "tech": "TECH MODE",
        "business": "BUSINESS / LANGUAGE MODE",
        "excel": "EXCEL / OPS MODE",
    }[name]
    print(f"\n{'=' * 65}")
    print(f"  {label}")
    print(f"{'=' * 65}")

    shown = 0
    for _, ((s, matched), job) in enumerate(scored, 1):
        if shown >= limit:
            break
        if s < 18:
            continue
        shown += 1
        print_job_card(shown, s, matched, job)

    if shown == 0:
        print("\n  No strong matches in this mode right now.")


def best_cross_mode_picks(results, limit=10):
    picks = []
    seen = set()

    for mode_name in ("tech", "business", "excel"):
        mode_scored = sorted(
            [(score_for_mode(job, mode_name), job) for job in results],
            reverse=True,
            key=lambda x: x[0][0],
        )
        for (s, matched), job in mode_scored:
            if s < 18:
                continue
            cipher = job.get("ciphertext")
            if not cipher or cipher in seen:
                continue
            seen.add(cipher)
            picks.append((mode_name, s, matched, job))
            break

    overall_scored = sorted(
        [(score(job), job) for job in results],
        reverse=True,
        key=lambda x: x[0][0],
    )
    for (s, matched), job in overall_scored:
        cipher = job.get("ciphertext")
        if not cipher or cipher in seen or s < 21:
            continue
        seen.add(cipher)
        picks.append(("overall", s, matched, job))
        if len(picks) >= limit:
            break

    picks.sort(key=lambda x: x[1], reverse=True)
    return picks[:limit]


def main():
    parser = argparse.ArgumentParser(description="Browse Upwork best matches with mode-based ranking.")
    parser.add_argument(
        "--mode",
        choices=["all", "tech", "business", "excel"],
        default="all",
        help="Filter the primary ranking to one mode; default shows overall plus all mode buckets.",
    )
    parser.add_argument(
        "--curl-file",
        default=str(DEFAULT_CURL_FILE),
        help="Path to a raw 'Copy as cURL (bash)' file for the best matches request.",
    )
    args = parser.parse_args()

    curl_file = Path(args.curl_file).expanduser()

    print("=" * 65)
    print("  UPWORK BEST MATCHES — CLI TRIAGE")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("=" * 65 + "\n")

    print("Fetching Best Matches feed...", end=" ", flush=True)
    results, paging = fetch_best_matches(curl_file)
    if not results:
        print("No results returned.")
        return

    total = paging.get("total", len(results))
    print(f"{len(results)} jobs returned (feed total: {total})\n")

    if args.mode == "all":
        scored = sorted(
            [(score(job), job) for job in results],
            reverse=True,
            key=lambda x: x[0][0],
        )

        curated = best_cross_mode_picks(results, limit=10)
        print(f"{'=' * 65}")
        print("  BEST OVERALL PICKS (cross-mode)")
        print(f"{'=' * 65}")
        for rank, (mode_name, s, matched, job) in enumerate(curated, 1):
            print_job_card(rank, s, matched, job)
            print(f"  Mode: {mode_name}")

        print(f"\n{'=' * 65}")
        print("  ALL JOBS (sorted by relevance score)")
        print(f"{'=' * 65}")
        for rank, ((s, matched), job) in enumerate(scored, 1):
            print_job_card(rank, s, matched, job)
    else:
        scored = sorted(
            [(score_for_mode(job, args.mode), job) for job in results],
            reverse=True,
            key=lambda x: x[0][0],
        )
        mode_title = {
            "tech": "TECH MODE JOBS",
            "business": "BUSINESS / LANGUAGE MODE JOBS",
            "excel": "EXCEL / OPS MODE JOBS",
        }[args.mode]
        print(f"{'=' * 65}")
        print(f"  {mode_title}")
        print(f"{'=' * 65}")
        for rank, ((s, matched), job) in enumerate(scored, 1):
            print_job_card(rank, s, matched, job)

    good = [(s, matched, job) for (s, matched), job in scored if s >= 21]
    print(f"\n{'=' * 65}")
    print(f"  SUMMARY: {len(results)} jobs fetched | {len(good)} scoring ≥21 (recommended)")
    print(f"{'=' * 65}")

    if args.mode == "all":
        for mode_name in ("tech", "business", "excel"):
            mode_scored = sorted(
                [(score_for_mode(job, mode_name), job) for job in results],
                reverse=True,
                key=lambda x: x[0][0],
            )
            print_mode_section(mode_name, mode_scored)

    print("\n  Tip: run with --mode tech | --mode business | --mode excel")
    print("  Tip: copy a fresh Upwork browser cURL into upwork_best_matches.curl when auth expires.\n")


if __name__ == "__main__":
    main()
