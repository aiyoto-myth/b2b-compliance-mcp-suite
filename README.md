# B2B & Compliance Intelligence MCP Suite (5 Live Zero-API-Key Apify Actors)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-aiyoto-myth-b2b-compliance-mcp-suite-dd9114c7/badge.svg)](https://www.tensorblock.co/mcp/servers/github-aiyoto-myth-b2b-compliance-mcp-suite-dd9114c7)

A developer-first open-source MCP configuration kit and lightweight zero-dependency Python client for **5 live, public, zero-API-key B2B, compliance, security, and AI-readiness Apify Actors** published under `aiyoto-mythos`.

Every Actor runs pure HTTP at `256 MB` memory against authoritative public registries and live network endpoints—no headless browser overhead, no third-party SaaS API keys, strict SSRF protection on web probes, and deterministic Pay-Per-Event (PPE) billing.

---

## Live Public Apify Actors (5 Tools)

All 5 Actors below are live on the Apify Store (`isPublic=True`, `PAY_PER_EVENT`) and exposed over Apify's hosted Streamable HTTP MCP server:

| # | Actor | Live Apify Store URL | Official Public Data Sources |
|---:|---|---|---|
| 1 | **B2B Email & Phone Verifier** | [apify.com/aiyoto-mythos/b2b-email-phone-verifier](https://apify.com/aiyoto-mythos/b2b-email-phone-verifier) | Live DNS (MX/SPF/DMARC), non-intrusive SMTP RCPT & catch-all probe, `libphonenumber` E.164 |
| 2 | **SEC EDGAR Filings & Form 4 Intel** | [apify.com/aiyoto-mythos/b2b-sec-edgar-filings-intel](https://apify.com/aiyoto-mythos/b2b-sec-edgar-filings-intel) | Official SEC EDGAR (`data.sec.gov`) submissions, XBRL `companyfacts`, Form 4 insider XML |
| 3 | **CVE, CISA KEV, EPSS & OSV Vuln Intel** | [apify.com/aiyoto-mythos/b2b-cve-epss-kev-vuln-intel](https://apify.com/aiyoto-mythos/b2b-cve-epss-kev-vuln-intel) | CISA KEV JSON catalog, FIRST.org EPSS API, OSV.dev (npm/PyPI/Go/Cargo/Maven/NuGet), NVD 2.0 fallback |
| 4 | **Global Sanctions & Watchlist Screener** | [apify.com/aiyoto-mythos/b2b-sanctions-watchlist-screener](https://apify.com/aiyoto-mythos/b2b-sanctions-watchlist-screener) | Live US Treasury OFAC SDN + ALT (`alt.csv`) and UN Security Council Consolidated XML |
| 5 | **Website `llms.txt` & AI-Readiness Auditor** | [apify.com/aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor](https://apify.com/aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor) | Live `/llms.txt`, `/llms-full.txt`, `/robots.txt` AI crawler rules (`GPTBot`, `ClaudeBot`, `PerplexityBot`, `OAI-SearchBot`, `Google-Extended`), JSON-LD, LLM Markdown |

### Combined Hosted MCP Endpoint (All 5 Live Tools)

```text
https://mcp.apify.com/?actors=aiyoto-mythos/b2b-email-phone-verifier,aiyoto-mythos/b2b-sec-edgar-filings-intel,aiyoto-mythos/b2b-cve-epss-kev-vuln-intel,aiyoto-mythos/b2b-sanctions-watchlist-screener,aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor
```

You can also mount any single tool to keep your agent's tool budget small:

```text
https://mcp.apify.com/?actors=aiyoto-mythos/<actor-slug>
```

---

## Quickstart: Connect to Your MCP Client

Create a free Apify account and generate an API token at [console.apify.com/settings/integrations](https://console.apify.com/settings/integrations) (Apify includes free monthly platform credit). Replace `YOUR_APIFY_TOKEN` below—never commit real tokens.

### Claude Desktop (`claude_desktop_config.json`)

Drop-in file: [`configs/claude_desktop_config.json`](configs/claude_desktop_config.json)

```json
{
  "mcpServers": {
    "b2b-compliance-mcp-suite": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://mcp.apify.com/?actors=aiyoto-mythos/b2b-email-phone-verifier,aiyoto-mythos/b2b-sec-edgar-filings-intel,aiyoto-mythos/b2b-cve-epss-kev-vuln-intel,aiyoto-mythos/b2b-sanctions-watchlist-screener,aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor",
        "--header",
        "Authorization: Bearer YOUR_APIFY_TOKEN"
      ]
    }
  }
}
```

### Cursor (`.cursor/mcp.json` or `~/.cursor/mcp.json`)

Drop-in file: [`configs/cursor_mcp.json`](configs/cursor_mcp.json)

```json
{
  "mcpServers": {
    "b2b-compliance-mcp-suite": {
      "url": "https://mcp.apify.com/?actors=aiyoto-mythos/b2b-email-phone-verifier,aiyoto-mythos/b2b-sec-edgar-filings-intel,aiyoto-mythos/b2b-cve-epss-kev-vuln-intel,aiyoto-mythos/b2b-sanctions-watchlist-screener,aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

### Windsurf (`~/.codeium/windsurf/mcp_config.json`)

Drop-in file: [`configs/windsurf_mcp_config.json`](configs/windsurf_mcp_config.json)

```json
{
  "mcpServers": {
    "b2b-compliance-mcp-suite": {
      "serverUrl": "https://mcp.apify.com/?actors=aiyoto-mythos/b2b-email-phone-verifier,aiyoto-mythos/b2b-sec-edgar-filings-intel,aiyoto-mythos/b2b-cve-epss-kev-vuln-intel,aiyoto-mythos/b2b-sanctions-watchlist-screener,aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

### Claude Code CLI

```bash
claude mcp add --transport http b2b-compliance-mcp-suite \
  "https://mcp.apify.com/?actors=aiyoto-mythos/b2b-email-phone-verifier,aiyoto-mythos/b2b-sec-edgar-filings-intel,aiyoto-mythos/b2b-cve-epss-kev-vuln-intel,aiyoto-mythos/b2b-sanctions-watchlist-screener,aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor" \
  --header "Authorization: Bearer YOUR_APIFY_TOKEN"
```

### n8n (MCP Client Tool Node)

- **Endpoint:** `https://mcp.apify.com/?actors=aiyoto-mythos/b2b-sec-edgar-filings-intel` (or the full comma-separated list)
- **Server Transport:** `HTTP Streamable`
- **Authentication:** `Header Auth` → `Authorization: Bearer YOUR_APIFY_TOKEN`

---

## Quickstart: Python & `curl`

### Option A: Official `apify-client`

```bash
pip install apify-client
```

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

# Example: enrich CVE-2021-44228 + scan PyPI urllib3@1.26.4
run = client.actor("aiyoto-mythos/b2b-cve-epss-kev-vuln-intel").call(
    run_input={
        "cves": ["CVE-2021-44228"],
        "packages": [{"ecosystem": "PyPI", "name": "urllib3", "version": "1.26.4"}],
    }
)
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item["target_id"], item["remediation_priority"], item["risk_score"])
```

### Option B: Included Zero-Dependency Python Wrapper (`b2b_mcp_suite`)

This repository ships a lightweight Python stdlib wrapper (`b2b_mcp_suite`) with typed payload builders, an MCP URL builder, and a PPE cost estimator:

```bash
# Dry-run all 5 tools offline (prints endpoints, payloads & estimated PPE costs — zero API key needed):
python3 examples/run_all_5_demo.py

# Run live against Apify Cloud:
APIFY_TOKEN=YOUR_APIFY_TOKEN python3 examples/run_all_5_demo.py --live --only b2b-sec-edgar-filings-intel

# Run test suite:
pytest
```

```python
from b2b_mcp_suite import B2BMcpSuiteClient

client = B2BMcpSuiteClient()  # reads APIFY_TOKEN from environment
sec_rows = client.fetch_sec_edgar(tickers=["AAPL"])
sanctions_rows = client.screen_sanctions(
    entities=[{"name": "Stripe Inc", "type": "organization"}]
)
```

### Option C: Direct `curl` (Synchronous Dataset Items)

```bash
curl -sS -X POST \
  "https://api.apify.com/v2/acts/aiyoto-mythos~b2b-llms-txt-ai-readiness-auditor/run-sync-get-dataset-items?memory=256" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"domains": ["stripe.com"], "includeLlmsFull": true, "includeRobotsTxt": true}'
```

---

## Transparent Pay-Per-Event (PPE) Pricing

All 5 Actors deduplicate inputs before billing and use transparent Pay-Per-Event schedules on Apify Store:

| Actor | Billable Event | Price (USD) |
|---|---|---:|
| `b2b-email-phone-verifier` | `email-verified` | `$0.0015` |
| | `phone-verified` | `$0.0010` |
| `b2b-sec-edgar-filings-intel` | `actor-start` | `$0.0050` |
| | `company-sec-profile` | `$0.0150` |
| | `xbrl-financials-extracted` | `$0.0100` |
| | `insider-form4-extracted` | `$0.0050` |
| `b2b-cve-epss-kev-vuln-intel` | `actor-start` | `$0.0050` |
| | `cve-enriched` | `$0.0100` |
| | `package-scanned` | `$0.0150` |
| `b2b-sanctions-watchlist-screener` | `actor-start` | `$0.0050` |
| | `entity-screened` | `$0.0150` |
| | `sanctions-hit-evidence` | `$0.0050` |
| `b2b-llms-txt-ai-readiness-auditor` | `actor-start` | `$0.0050` |
| | `domain-ai-readiness-audited` | `$0.0150` |
| | `llms-full-inspection` | `$0.0050` |
| | `markdown-extraction` | `$0.0050` |

---

## Verified Sample JSON Outputs

All excerpts below are verbatim from Apify Cloud verification runs (`256 MB`, `exit_code: 0`):

### 1. `b2b-email-phone-verifier`

```json
{
  "record_type": "phone",
  "record_id": "phone-1",
  "input": "+1 (415) 890-1234",
  "normalized": "+14158901234",
  "status": "valid",
  "is_valid": true,
  "confidence_score": 92,
  "risk_flags": [],
  "phone": {
    "e164": "+14158901234",
    "country_iso2": "US",
    "country_name": "United States",
    "location": "California",
    "timezones": ["America/Los_Angeles"],
    "number_type": "fixed_line_or_mobile",
    "enrichment_engine": "libphonenumber"
  }
}
```

### 2. `b2b-sec-edgar-filings-intel`

```json
{
  "schema_version": "1.0",
  "ticker": "AAPL",
  "cik": "0000320193",
  "entity_name": "Apple Inc.",
  "resolved": true,
  "financial_summary": {
    "latest_annual_revenue_usd": 478834000000,
    "latest_annual_revenue_period_end": "2026-09-26",
    "revenue_yoy_growth_pct": 15.06,
    "latest_annual_net_income_usd": 132175000000,
    "net_margin_pct": 27.6,
    "operating_margin_pct": 33.01
  },
  "insider_form4": {
    "recent_form4_count": 10,
    "xml_filings_parsed": 5,
    "open_market_sell_count": 5,
    "open_market_sells_usd": 3371796.72
  }
}
```

### 3. `b2b-cve-epss-kev-vuln-intel`

```json
{
  "query_type": "cve",
  "target_id": "CVE-2021-44228",
  "remediation_priority": "CRITICAL",
  "risk_score": 100,
  "cisa_kev": {
    "in_kev": true,
    "vendor_project": "Apache",
    "product": "Log4j2",
    "date_added": "2021-12-10",
    "known_ransomware_campaign_use": "Known",
    "catalog_version": "2026.12.23"
  },
  "epss": {
    "score": 0.99999,
    "percentile": 1,
    "date": "2026-12-26"
  }
}
```

### 4. `b2b-sanctions-watchlist-screener`

```json
{
  "query_name": "Lazarus Group",
  "query_type": "organization",
  "match_status": "EXACT_MATCH",
  "risk_level": "CRITICAL",
  "highest_score": 1,
  "matches_found": 1,
  "compliance_summary": {
    "disposition": "BLOCK_AND_ESCALATE",
    "requires_manual_review": true,
    "matched_sources": ["OFAC_SDN"],
    "matched_programs": ["DPRK3"],
    "audit_statement": "EXACT_MATCH (1.0000) for 'Lazarus Group' against OFAC_SDN (DPRK3)."
  }
}
```

### 5. `b2b-llms-txt-ai-readiness-auditor`

```json
{
  "domain": "stripe.com",
  "ai_readiness_score": 88,
  "grade": "A",
  "score_breakdown": {
    "llms_txt_score": 25,
    "ai_crawler_policy_score": 23,
    "structured_data_score": 25,
    "llm_content_readiness_score": 15
  },
  "llms_txt": {
    "found": true,
    "status_code": 200,
    "final_url": "https://stripe.com/llms.txt",
    "byte_size": 69815,
    "word_count": 8022,
    "spec_compliant_header": true,
    "section_count": 31,
    "link_count": 307
  }
}
```

---

## Security & Operational Notes

- **Zero External API Keys:** Every Actor queries authoritative public feeds directly (`data.sec.gov`, US Treasury OFAC, UN Consolidated XML, CISA KEV, FIRST EPSS, OSV.dev, public DNS/SMTP/HTTP).
- **SSRF Protection:** Web-probing Actors resolve hostnames and block private, loopback, link-local, multicast, and reserved IP ranges.
- **Compliance Disclaimer:** The sanctions screener and regulatory tools assist automated triage and due diligence; always retain human compliance sign-off for regulated AML/KYC decisions.

---

## License

MIT — see [`LICENSE`](LICENSE).
