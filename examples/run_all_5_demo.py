#!/usr/bin/env python3
"""End-to-end demo across all 5 live B2B & Compliance MCP Apify Actors.

Usage:
  # Dry-run (default, zero API calls, zero cost — prints endpoints, payloads & PPE estimates):
  python3 examples/run_all_5_demo.py

  # Live execution against Apify Cloud (requires APIFY_TOKEN in env):
  APIFY_TOKEN=apify_api_xxx python3 examples/run_all_5_demo.py --live
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Allow running directly as `python3 examples/run_all_5_demo.py` without pip install
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from b2b_mcp_suite import (  # noqa: E402
    COMBINED_MCP_URL,
    LIVE_ACTORS,
    B2BMcpSuiteClient,
    estimate_run_cost,
)


def build_demo_plan(client: B2BMcpSuiteClient) -> list[dict[str, Any]]:
    """Construct reproducible sample payloads and PPE cost estimates for all 5 live Actors."""
    return [
        {
            "slug": "b2b-email-phone-verifier",
            "payload": client.build_email_phone_payload(
                emails=["alex.rivera@stripe.com"],
                phones=["+1 (415) 890-1234"],
            ),
            "estimated_cost_usd": estimate_run_cost(
                "b2b-email-phone-verifier",
                {"email-verified": 1, "phone-verified": 1},
            ),
        },
        {
            "slug": "b2b-sec-edgar-filings-intel",
            "payload": client.build_sec_edgar_payload(
                tickers=["AAPL"],
                max_filings_per_company=5,
                max_form4_xml_to_parse=3,
            ),
            "estimated_cost_usd": estimate_run_cost(
                "b2b-sec-edgar-filings-intel",
                {
                    "actor-start": 1,
                    "company-sec-profile": 1,
                    "xbrl-financials-extracted": 1,
                    "insider-form4-extracted": 1,
                },
            ),
        },
        {
            "slug": "b2b-cve-epss-kev-vuln-intel",
            "payload": client.build_vuln_intel_payload(
                cves=["CVE-2021-44228"],
                packages=[{"ecosystem": "PyPI", "name": "urllib3", "version": "1.26.4"}],
            ),
            "estimated_cost_usd": estimate_run_cost(
                "b2b-cve-epss-kev-vuln-intel",
                {"actor-start": 1, "cve-enriched": 1, "package-scanned": 1},
            ),
        },
        {
            "slug": "b2b-sanctions-watchlist-screener",
            "payload": client.build_sanctions_payload(
                entities=[
                    {"name": "Stripe Inc", "type": "organization"},
                    {"name": "Lazarus Group", "type": "organization"},
                ],
            ),
            "estimated_cost_usd": estimate_run_cost(
                "b2b-sanctions-watchlist-screener",
                {"actor-start": 1, "entity-screened": 2, "sanctions-hit-evidence": 1},
            ),
        },
        {
            "slug": "b2b-llms-txt-ai-readiness-auditor",
            "payload": client.build_ai_readiness_payload(
                domains=["stripe.com"],
                max_markdown_chars=1200,
            ),
            "estimated_cost_usd": estimate_run_cost(
                "b2b-llms-txt-ai-readiness-auditor",
                {
                    "actor-start": 1,
                    "domain-ai-readiness-audited": 1,
                    "llms-full-inspection": 1,
                    "markdown-extraction": 1,
                },
            ),
        },
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run or dry-run all 5 live B2B & Compliance MCP Apify Actors."
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Execute live Apify API calls (requires APIFY_TOKEN in environment).",
    )
    parser.add_argument(
        "--only",
        choices=sorted(LIVE_ACTORS.keys()),
        help="Optional single Actor slug to run.",
    )
    args = parser.parse_args(argv)

    client = B2BMcpSuiteClient()
    plan = build_demo_plan(client)
    if args.only:
        plan = [step for step in plan if step["slug"] == args.only]

    print(f"Combined Apify Hosted MCP Endpoint:\n  {COMBINED_MCP_URL}\n")

    total_est = 0.0
    for step in plan:
        slug = step["slug"]
        spec = LIVE_ACTORS[slug]
        est = step["estimated_cost_usd"]
        total_est += est
        print(f"=== {spec.title} ({spec.full_slug}) ===")
        print(f"Store URL : {spec.store_url}")
        print(f"REST URL  : {client.build_sync_run_url(slug)}")
        print(f"MCP Tool  : {spec.mcp_tool_name}")
        print(f"Est. PPE  : ${est:.4f}")

        if not args.live:
            print("Payload   :", json.dumps(step["payload"]))
            print()
            continue

        items = client.run_actor_sync(slug, step["payload"])
        print(f"Returned  : {len(items)} dataset item(s)")
        if items:
            print(json.dumps(items[0], indent=2)[:1000])
        print()

    mode = "LIVE" if args.live else "DRY-RUN"
    print(f"[{mode}] Planned {len(plan)} Actor(s) | Estimated total PPE: ${total_est:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
