"""Unit tests for b2b_mcp_suite client, MCP config files, and examples/run_all_5_demo.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.request import Request

import pytest

from b2b_mcp_suite import (
    COMBINED_MCP_URL,
    LIVE_ACTORS,
    B2BMcpSuiteClient,
    build_mcp_url,
    estimate_run_cost,
)
from examples.run_all_5_demo import build_demo_plan, main as demo_main

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_live_actors_registry_has_exact_five_public_actors() -> None:
    expected_slugs = {
        "b2b-email-phone-verifier",
        "b2b-sec-edgar-filings-intel",
        "b2b-cve-epss-kev-vuln-intel",
        "b2b-sanctions-watchlist-screener",
        "b2b-llms-txt-ai-readiness-auditor",
    }
    assert set(LIVE_ACTORS.keys()) == expected_slugs
    for slug, spec in LIVE_ACTORS.items():
        assert spec.store_url == f"https://apify.com/aiyoto-mythos/{slug}"
        assert spec.full_slug == f"aiyoto-mythos/{slug}"
        assert spec.api_actor_path == f"aiyoto-mythos~{slug}"
        assert spec.mcp_tool_name == f"aiyoto-mythos--{slug}"
        assert spec.ppe_events_usd


def test_build_mcp_url_single_and_combined() -> None:
    single = build_mcp_url(["b2b-sec-edgar-filings-intel"])
    assert single == "https://mcp.apify.com/?actors=aiyoto-mythos/b2b-sec-edgar-filings-intel"

    assert COMBINED_MCP_URL.startswith("https://mcp.apify.com/?actors=")
    for slug in LIVE_ACTORS:
        assert f"aiyoto-mythos/{slug}" in COMBINED_MCP_URL

    with pytest.raises(ValueError):
        build_mcp_url([])
    with pytest.raises(ValueError):
        build_mcp_url(["nonexistent-actor"])


def test_estimate_run_cost() -> None:
    assert estimate_run_cost(
        "b2b-email-phone-verifier", {"email-verified": 10, "phone-verified": 5}
    ) == pytest.approx(0.02)
    assert estimate_run_cost(
        "b2b-sec-edgar-filings-intel",
        {
            "actor-start": 1,
            "company-sec-profile": 2,
            "xbrl-financials-extracted": 2,
            "insider-form4-extracted": 2,
        },
    ) == pytest.approx(0.065)
    assert estimate_run_cost(
        "b2b-cve-epss-kev-vuln-intel",
        {"actor-start": 1, "cve-enriched": 2, "package-scanned": 1},
    ) == pytest.approx(0.04)
    assert estimate_run_cost(
        "b2b-sanctions-watchlist-screener",
        {"actor-start": 1, "entity-screened": 2, "sanctions-hit-evidence": 1},
    ) == pytest.approx(0.04)
    assert estimate_run_cost(
        "b2b-llms-txt-ai-readiness-auditor",
        {
            "actor-start": 1,
            "domain-ai-readiness-audited": 1,
            "llms-full-inspection": 1,
            "markdown-extraction": 1,
        },
    ) == pytest.approx(0.03)

    with pytest.raises(ValueError):
        estimate_run_cost("b2b-email-phone-verifier", {"bad-event": 1})
    with pytest.raises(ValueError):
        estimate_run_cost("b2b-email-phone-verifier", {"email-verified": -1})


def test_payload_builders_validation_and_shapes() -> None:
    p1 = B2BMcpSuiteClient.build_email_phone_payload(
        emails=["alex@stripe.com"], phones=["+14158901234"], default_country="us"
    )
    assert p1["defaultCountry"] == "US"
    assert p1["deduplicate"] is True
    with pytest.raises(ValueError):
        B2BMcpSuiteClient.build_email_phone_payload()

    p2 = B2BMcpSuiteClient.build_sec_edgar_payload(tickers=[" aapl ", "msft"])
    assert p2["tickers"] == ["AAPL", "MSFT"]
    with pytest.raises(ValueError):
        B2BMcpSuiteClient.build_sec_edgar_payload()

    p3 = B2BMcpSuiteClient.build_vuln_intel_payload(
        cves=["cve-2021-44228"],
        packages=[{"ecosystem": "PyPI", "name": "urllib3", "version": "1.26.4"}],
    )
    assert p3["cves"] == ["CVE-2021-44228"]
    assert len(p3["packages"]) == 1
    with pytest.raises(ValueError):
        B2BMcpSuiteClient.build_vuln_intel_payload()

    p4 = B2BMcpSuiteClient.build_sanctions_payload(entities=["Lazarus Group"])
    assert p4["matchThreshold"] == 0.80
    with pytest.raises(ValueError):
        B2BMcpSuiteClient.build_sanctions_payload(entities=[])
    with pytest.raises(ValueError):
        B2BMcpSuiteClient.build_sanctions_payload(entities=["Acme"], match_threshold=0.2)

    p5 = B2BMcpSuiteClient.build_ai_readiness_payload(domains=[" stripe.com "])
    assert p5["domains"] == ["stripe.com"]
    with pytest.raises(ValueError):
        B2BMcpSuiteClient.build_ai_readiness_payload(domains=[])


def test_client_run_actor_sync_mocked_transport() -> None:
    captured: dict[str, Any] = {}

    def fake_transport(req: Request, timeout: int) -> bytes:
        captured["url"] = req.full_url
        captured["auth"] = req.get_header("Authorization")
        captured["method"] = req.get_method()
        captured["body"] = json.loads((req.data or b"{}").decode("utf-8"))
        captured["timeout"] = timeout
        return json.dumps([{"ticker": "AAPL", "resolved": True}]).encode("utf-8")

    client = B2BMcpSuiteClient(token="test_token_123", timeout_seconds=45, transport=fake_transport)
    items = client.fetch_sec_edgar(tickers=["AAPL"])
    assert items == [{"ticker": "AAPL", "resolved": True}]
    assert captured["url"] == (
        "https://api.apify.com/v2/acts/aiyoto-mythos~b2b-sec-edgar-filings-intel/"
        "run-sync-get-dataset-items?memory=256"
    )
    assert captured["auth"] == "Bearer test_token_123"
    assert captured["method"] == "POST"
    assert captured["body"]["tickers"] == ["AAPL"]
    assert captured["timeout"] == 45


def test_client_requires_token_for_live_call() -> None:
    client = B2BMcpSuiteClient(token="")
    with pytest.raises(ValueError, match="APIFY_TOKEN"):
        client.audit_ai_readiness(domains=["stripe.com"])


def test_mcp_config_files_are_valid_json_and_match_combined_url() -> None:
    config_files = [
        REPO_ROOT / "configs" / "claude_desktop_config.json",
        REPO_ROOT / "configs" / "cursor_mcp.json",
        REPO_ROOT / "configs" / "windsurf_mcp_config.json",
    ]
    for cfg_path in config_files:
        raw = cfg_path.read_text(encoding="utf-8")
        data = json.loads(raw)
        assert "mcpServers" in data
        assert COMBINED_MCP_URL in raw
        assert "YOUR_APIFY_TOKEN" in raw


def test_demo_plan_and_dry_run_cli(capsys: pytest.CaptureFixture[str]) -> None:
    plan = build_demo_plan(B2BMcpSuiteClient(token=""))
    assert len(plan) == 5
    assert {step["slug"] for step in plan} == set(LIVE_ACTORS.keys())

    rc = demo_main([])
    assert rc == 0
    out = capsys.readouterr().out
    assert "[DRY-RUN] Planned 5 Actor(s)" in out
    assert COMBINED_MCP_URL in out

    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "examples" / "run_all_5_demo.py"), "--only", "b2b-cve-epss-kev-vuln-intel"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "b2b-cve-epss-kev-vuln-intel" in proc.stdout
    assert "[DRY-RUN] Planned 1 Actor(s)" in proc.stdout
