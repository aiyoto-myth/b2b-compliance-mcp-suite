"""Zero-dependency Python client for the 5 live B2B & Compliance MCP Apify Actors."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

ACCOUNT_USERNAME = "aiyoto-mythos"
APIFY_API_BASE = "https://api.apify.com/v2"
APIFY_MCP_BASE = "https://mcp.apify.com/"


@dataclass(frozen=True)
class ActorSpec:
    """Metadata and Pay-Per-Event pricing for a live public Apify Actor."""

    slug: str
    actor_id: str
    title: str
    store_url: str
    mcp_tool_name: str
    ppe_events_usd: Mapping[str, float]

    @property
    def full_slug(self) -> str:
        return f"{ACCOUNT_USERNAME}/{self.slug}"

    @property
    def api_actor_path(self) -> str:
        """Apify REST v2 actor identifier using tilde notation (`username~slug`)."""
        return f"{ACCOUNT_USERNAME}~{self.slug}"


LIVE_ACTORS: dict[str, ActorSpec] = {
    "b2b-email-phone-verifier": ActorSpec(
        slug="b2b-email-phone-verifier",
        actor_id="xiV6XO9AeNEekHdFO",
        title="B2B Email & Phone Verifier",
        store_url="https://apify.com/aiyoto-mythos/b2b-email-phone-verifier",
        mcp_tool_name="aiyoto-mythos--b2b-email-phone-verifier",
        ppe_events_usd={
            "email-verified": 0.0015,
            "phone-verified": 0.001,
        },
    ),
    "b2b-sec-edgar-filings-intel": ActorSpec(
        slug="b2b-sec-edgar-filings-intel",
        actor_id="mk3zr3FyurkJTnsoE",
        title="B2B SEC EDGAR 10-K/10-Q/8-K & Form 4 Financial Intel",
        store_url="https://apify.com/aiyoto-mythos/b2b-sec-edgar-filings-intel",
        mcp_tool_name="aiyoto-mythos--b2b-sec-edgar-filings-intel",
        ppe_events_usd={
            "actor-start": 0.005,
            "company-sec-profile": 0.015,
            "xbrl-financials-extracted": 0.01,
            "insider-form4-extracted": 0.005,
        },
    ),
    "b2b-cve-epss-kev-vuln-intel": ActorSpec(
        slug="b2b-cve-epss-kev-vuln-intel",
        actor_id="FooXrfQZPo3eAGIJ7",
        title="B2B CVE, CISA KEV, EPSS & OSV Vulnerability Intel",
        store_url="https://apify.com/aiyoto-mythos/b2b-cve-epss-kev-vuln-intel",
        mcp_tool_name="aiyoto-mythos--b2b-cve-epss-kev-vuln-intel",
        ppe_events_usd={
            "actor-start": 0.005,
            "cve-enriched": 0.01,
            "package-scanned": 0.015,
        },
    ),
    "b2b-sanctions-watchlist-screener": ActorSpec(
        slug="b2b-sanctions-watchlist-screener",
        actor_id="J9cPXXpYsYrATUE65",
        title="B2B Global Sanctions & Watchlist Screener (OFAC/UN)",
        store_url="https://apify.com/aiyoto-mythos/b2b-sanctions-watchlist-screener",
        mcp_tool_name="aiyoto-mythos--b2b-sanctions-watchlist-screener",
        ppe_events_usd={
            "actor-start": 0.005,
            "entity-screened": 0.015,
            "sanctions-hit-evidence": 0.005,
        },
    ),
    "b2b-llms-txt-ai-readiness-auditor": ActorSpec(
        slug="b2b-llms-txt-ai-readiness-auditor",
        actor_id="mAoxFLtVpZoZwrGbt",
        title="B2B Website AI-Readiness, llms.txt & AI-Bot Auditor",
        store_url="https://apify.com/aiyoto-mythos/b2b-llms-txt-ai-readiness-auditor",
        mcp_tool_name="aiyoto-mythos--b2b-llms-txt-ai-readiness-auditor",
        ppe_events_usd={
            "actor-start": 0.005,
            "domain-ai-readiness-audited": 0.015,
            "llms-full-inspection": 0.005,
            "markdown-extraction": 0.005,
        },
    ),
}


def build_mcp_url(slugs: Sequence[str] | None = None) -> str:
    """Build an Apify hosted Streamable HTTP MCP endpoint URL for one or more live Actors."""
    selected = list(LIVE_ACTORS.keys()) if slugs is None else list(slugs)
    if not selected:
        raise ValueError("At least one Actor slug is required.")
    unknown = [s for s in selected if s not in LIVE_ACTORS]
    if unknown:
        raise ValueError(f"Unknown Actor slug(s): {', '.join(unknown)}")
    actors_param = ",".join(LIVE_ACTORS[s].full_slug for s in selected)
    return f"{APIFY_MCP_BASE}?actors={actors_param}"


COMBINED_MCP_URL = build_mcp_url()


def estimate_run_cost(slug: str, event_counts: Mapping[str, int]) -> float:
    """Estimate Pay-Per-Event (PPE) cost in USD for an Actor run."""
    if slug not in LIVE_ACTORS:
        raise ValueError(f"Unknown Actor slug: {slug}")
    pricing = LIVE_ACTORS[slug].ppe_events_usd
    total = 0.0
    for event_name, count in event_counts.items():
        if event_name not in pricing:
            raise ValueError(f"Unknown PPE event '{event_name}' for '{slug}'")
        if count < 0:
            raise ValueError(f"Event count must be >= 0 for '{event_name}'")
        total += pricing[event_name] * count
    return round(total, 6)


class B2BMcpSuiteClient:
    """Thin stdlib HTTP client for calling the 5 live Apify Actors synchronously."""

    def __init__(
        self,
        token: str | None = None,
        *,
        api_base: str = APIFY_API_BASE,
        timeout_seconds: int = 120,
        transport: Callable[[urllib.request.Request, int], bytes] | None = None,
    ) -> None:
        self.token = token if token is not None else os.environ.get("APIFY_TOKEN", "").strip()
        self.api_base = api_base.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._transport = transport

    def build_sync_run_url(self, slug: str, *, memory_mbytes: int = 256) -> str:
        """Build the Apify REST API v2 sync run-and-return-dataset-items endpoint URL."""
        if slug not in LIVE_ACTORS:
            raise ValueError(f"Unknown Actor slug: {slug}")
        actor_path = LIVE_ACTORS[slug].api_actor_path
        query = urllib.parse.urlencode({"memory": memory_mbytes})
        return f"{self.api_base}/acts/{actor_path}/run-sync-get-dataset-items?{query}"

    def run_actor_sync(
        self,
        slug: str,
        run_input: dict[str, Any],
        *,
        memory_mbytes: int = 256,
    ) -> list[dict[str, Any]]:
        """Execute an Actor synchronously and return its structured JSON dataset items."""
        if not self.token:
            raise ValueError(
                "APIFY_TOKEN is required for live execution. "
                "Pass token=... or set the APIFY_TOKEN environment variable."
            )
        url = self.build_sync_run_url(slug, memory_mbytes=memory_mbytes)
        body = json.dumps(run_input).encode("utf-8")
        req = urllib.request.Request(
            url=url,
            data=body,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "b2b-compliance-mcp-suite/0.1.0",
            },
            method="POST",
        )
        if self._transport is not None:
            raw = self._transport(req, self.timeout_seconds)
        else:
            try:
                with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                    raw = resp.read()
            except urllib.error.HTTPError as exc:
                err_body = exc.read().decode("utf-8", errors="replace")[:400]
                raise RuntimeError(f"Apify API HTTP {exc.code} for {slug}: {err_body}") from None
        parsed = json.loads(raw.decode("utf-8"))
        if not isinstance(parsed, list):
            raise RuntimeError(f"Unexpected non-list response from {slug}: {type(parsed).__name__}")
        return parsed

    # ---- Typed payload builders (work offline / zero token required) ----

    @staticmethod
    def build_email_phone_payload(
        *,
        emails: Sequence[str] = (),
        phones: Sequence[str] = (),
        default_country: str = "US",
        check_dns: bool = True,
        check_smtp: bool = True,
        check_catch_all: bool = True,
    ) -> dict[str, Any]:
        if not emails and not phones:
            raise ValueError("Provide at least one email or phone number.")
        return {
            "emails": list(emails),
            "phones": list(phones),
            "defaultCountry": default_country.upper(),
            "checkDns": check_dns,
            "checkSmtp": check_smtp,
            "checkCatchAll": check_catch_all,
            "deduplicate": True,
            "webhookSafe": True,
        }

    @staticmethod
    def build_sec_edgar_payload(
        *,
        tickers: Sequence[str] = (),
        ciks: Sequence[str] = (),
        include_financials: bool = True,
        include_recent_filings: bool = True,
        include_insider_form4: bool = True,
        max_filings_per_company: int = 10,
        max_form4_xml_to_parse: int = 5,
    ) -> dict[str, Any]:
        if not tickers and not ciks:
            raise ValueError("Provide at least one ticker or SEC CIK.")
        payload: dict[str, Any] = {
            "includeFinancials": include_financials,
            "includeRecentFilings": include_recent_filings,
            "includeInsiderForm4": include_insider_form4,
            "maxFilingsPerCompany": max_filings_per_company,
            "maxForm4XmlToParse": max_form4_xml_to_parse,
        }
        if tickers:
            payload["tickers"] = [t.strip().upper() for t in tickers if t.strip()]
        if ciks:
            payload["ciks"] = [c.strip() for c in ciks if c.strip()]
        return payload

    @staticmethod
    def build_vuln_intel_payload(
        *,
        cves: Sequence[str] = (),
        packages: Sequence[dict[str, str] | str] = (),
        include_kev: bool = True,
        include_epss: bool = True,
        include_osv: bool = True,
        include_nvd_fallback: bool = True,
    ) -> dict[str, Any]:
        if not cves and not packages:
            raise ValueError("Provide at least one CVE ID or open-source package.")
        payload: dict[str, Any] = {
            "includeKev": include_kev,
            "includeEpss": include_epss,
            "includeOsv": include_osv,
            "includeNvdFallback": include_nvd_fallback,
        }
        if cves:
            payload["cves"] = [c.strip().upper() for c in cves if c.strip()]
        if packages:
            payload["packages"] = list(packages)
        return payload

    @staticmethod
    def build_sanctions_payload(
        *,
        entities: Sequence[dict[str, Any] | str],
        match_threshold: float = 0.80,
        exact_threshold: float = 0.96,
        include_ofac: bool = True,
        include_ofac_aliases: bool = True,
        include_un: bool = True,
    ) -> dict[str, Any]:
        if not entities:
            raise ValueError("Provide at least one entity or individual to screen.")
        if not (0.50 <= match_threshold <= 1.0):
            raise ValueError("match_threshold must be between 0.50 and 1.00.")
        if not (0.85 <= exact_threshold <= 1.0):
            raise ValueError("exact_threshold must be between 0.85 and 1.00.")
        return {
            "entities": list(entities),
            "matchThreshold": match_threshold,
            "exactThreshold": exact_threshold,
            "includeOfac": include_ofac,
            "includeOfacAliases": include_ofac_aliases,
            "includeUn": include_un,
        }

    @staticmethod
    def build_ai_readiness_payload(
        *,
        domains: Sequence[str],
        include_llms_full: bool = True,
        include_robots_txt: bool = True,
        include_homepage_audit: bool = True,
        include_markdown_preview: bool = True,
        max_markdown_chars: int = 2000,
    ) -> dict[str, Any]:
        cleaned = [d.strip() for d in domains if d.strip()]
        if not cleaned:
            raise ValueError("Provide at least one public domain to audit.")
        return {
            "domains": cleaned,
            "includeLlmsFull": include_llms_full,
            "includeRobotsTxt": include_robots_txt,
            "includeHomepageAudit": include_homepage_audit,
            "includeMarkdownPreview": include_markdown_preview,
            "maxMarkdownChars": max_markdown_chars,
        }

    # ---- High-level convenience methods ----

    def verify_contacts(self, **kwargs: Any) -> list[dict[str, Any]]:
        return self.run_actor_sync("b2b-email-phone-verifier", self.build_email_phone_payload(**kwargs))

    def fetch_sec_edgar(self, **kwargs: Any) -> list[dict[str, Any]]:
        return self.run_actor_sync("b2b-sec-edgar-filings-intel", self.build_sec_edgar_payload(**kwargs))

    def analyze_vulnerabilities(self, **kwargs: Any) -> list[dict[str, Any]]:
        return self.run_actor_sync("b2b-cve-epss-kev-vuln-intel", self.build_vuln_intel_payload(**kwargs))

    def screen_sanctions(self, **kwargs: Any) -> list[dict[str, Any]]:
        return self.run_actor_sync("b2b-sanctions-watchlist-screener", self.build_sanctions_payload(**kwargs))

    def audit_ai_readiness(self, **kwargs: Any) -> list[dict[str, Any]]:
        return self.run_actor_sync("b2b-llms-txt-ai-readiness-auditor", self.build_ai_readiness_payload(**kwargs))
