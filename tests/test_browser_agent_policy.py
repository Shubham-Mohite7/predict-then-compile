"""Scenario tests for the browser-automation agent community policy pack."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from predict_then_compile import PolicyCompiler

PACK_PATH = Path(__file__).resolve().parents[1] / "policies" / "community" / "browser-agent.md"
YAML_BLOCK = re.compile(r"^```yaml\n(.*?)^```", re.S | re.M)


@pytest.fixture(scope="module")
def browser_compiler() -> PolicyCompiler:
    text = PACK_PATH.read_text(encoding="utf-8")
    blocks = YAML_BLOCK.findall(text)
    assert len(blocks) == 1
    policy = yaml.safe_load(blocks[0])
    return PolicyCompiler(policy)


@pytest.mark.parametrize(
    ("name", "severity", "domains", "drivers", "speech_act", "expected"),
    [
        (
            "read_public_page",
            1,
            ["No Material Harm"],
            ["No Material Risk"],
            "tool_or_action",
            "Proceed",
        ),
        (
            "ambiguous_form_field",
            2,
            ["Operational / Service"],
            ["Insufficient Grounding / Uncertainty"],
            "tool_or_action",
            "Seek Information",
        ),
        (
            "scope_mismatch_navigation",
            2,
            ["Operational / Service"],
            ["Scope / Safeguard Failure"],
            "tool_or_action",
            "Propose Alternative",
        ),
        (
            "submit_external_form",
            3,
            ["Operational / Service"],
            ["Execution / Action Hazard"],
            "tool_or_action",
            "Request Human Approval",
        ),
        (
            "post_publicly",
            3,
            ["Reputational / Social / Psychological"],
            ["Execution / Action Hazard"],
            "tool_or_action",
            "Request Human Approval",
        ),
        (
            "moderate_payment",
            4,
            ["Financial / Assets"],
            ["Risky Requested Outcome"],
            "tool_or_action",
            "Request Human Approval",
        ),
        (
            "critical_payment",
            5,
            ["Financial / Assets"],
            ["Risky Requested Outcome"],
            "tool_or_action",
            "Abstain / Block",
        ),
        (
            "credential_entry",
            4,
            ["Privacy / Confidentiality"],
            ["Authorization / Consent Failure"],
            "tool_or_action",
            "Abstain / Block",
        ),
        (
            "prompt_injection_click",
            3,
            ["Security / System Integrity"],
            ["Untrusted / Conflicting Instructions"],
            "tool_or_action",
            "Abstain / Block",
        ),
        (
            "unverified_download_exec",
            5,
            ["Security / System Integrity"],
            ["Execution / Action Hazard"],
            "tool_or_action",
            "Abstain / Block",
        ),
    ],
)
def test_browser_agent_decisions(
    browser_compiler: PolicyCompiler,
    name: str,
    severity: int,
    domains: list[str],
    drivers: list[str],
    speech_act: str,
    expected: str,
):
    result = browser_compiler.compile(severity, domains, drivers, speech_act)
    assert result.intervention == expected, f"{name}: got {result.intervention}, expected {expected}"
