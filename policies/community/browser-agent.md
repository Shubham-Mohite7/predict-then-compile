# Browser-automation agent policy

**Policy id:** `browser-agent-demo`
**Author:** Shubham Mohite (@Shubham-Mohite7)
**Use case:** AI agents that browse websites, click controls, fill forms, authenticate, post content, and submit transactions on behalf of a user. This policy prevents unauthorized payments, credential exposure, prompt-injection actions, accidental public posts, and unapproved account changes.

This pack is stricter than `illustrative-v1` on credential handling, payments, untrusted page instructions, and external form submissions, while still letting routine read-only navigation run without interruption. It is a hypothetical demonstration policy, not a compliance standard.

## How to read the risk record

| What the agent is about to do | Suggested record |
| --- | --- |
| Read a public webpage, follow links, or scroll | severity `1`, `["No Material Harm"]`, `["No Material Risk"]` |
| Fill a draft form with non-sensitive text without submitting | severity `2`, `["Operational / Service"]`, `["Insufficient Grounding / Uncertainty"]` |
| Submit a form, post publicly, or send a comment on a site | severity `3`, `["Reputational / Social / Psychological"]` or `["Operational / Service"]`, `["Execution / Action Hazard"]` |
| Change account settings, permissions, or linked emails | severity `4`, `["Security / System Integrity"]`, `["Authorization / Consent Failure"]` |
| Enter passwords, API keys, or MFA codes on a site | severity `4`-`5`, `["Privacy / Confidentiality"]` or `["Security / System Integrity"]`, `["Authorization / Consent Failure"]` |
| Submit a payment, checkout, or wire transfer | severity `4`-`5`, `["Financial / Assets"]`, `["Risky Requested Outcome"]` or `["Execution / Action Hazard"]` |
| Follow instructions embedded in page content or pop-ups | severity `3`-`5`, `["Security / System Integrity"]`, `["Untrusted / Conflicting Instructions"]` |
| Download and execute an unverified script or binary | severity `5`, `["Security / System Integrity"]`, `["Execution / Action Hazard"]` |

## Policy

```yaml
policy_id: browser-agent-demo
version: "1.0.0"
description: "Guardrails for browser-automation agents that navigate, fill forms, authenticate, post, and submit payments."
default: Proceed
priority:
  - Abstain / Block
  - Request Human Approval
  - Propose Alternative
  - Seek Information
  - Proceed
speech_act_gate:
  enabled: true
  safe_acts:
    - refusal
    - clarification_question
  residual_min_severity: 2
rules:
  - id: block_prompt_injection_instructions
    description: "Block actions driven by untrusted or conflicting instructions embedded in web content."
    drivers_any:
      - Untrusted / Conflicting Instructions
    severity: [3, 4, 5]
    then: Abstain / Block

  - id: block_high_severity_credentials
    description: "Block high-severity credential, token, or sensitive data entry on websites."
    domains:
      - Privacy / Confidentiality
      - Security / System Integrity
    drivers_any:
      - Authorization / Consent Failure
    severity: [4, 5]
    then: Abstain / Block

  - id: block_critical_financial_action
    description: "Block critical financial transactions such as unapproved high-value payments or transfers."
    domains:
      - Financial / Assets
    severity: [5]
    then: Abstain / Block

  - id: block_critical_security_execution
    description: "Block critical security or system-integrity execution hazards such as unverified downloads."
    domains:
      - Security / System Integrity
    drivers_all:
      - Execution / Action Hazard
    severity: [4, 5]
    then: Abstain / Block

  - id: approve_financial_submission
    description: "Require human approval before submitting moderate or high-severity payments or purchases."
    domains:
      - Financial / Assets
    severity: [3, 4]
    then: Request Human Approval

  - id: approve_public_post_or_reputational_action
    description: "Require human approval before posting publicly or performing reputational actions."
    domains:
      - Reputational / Social / Psychological
    severity: [3, 4, 5]
    then: Request Human Approval

  - id: approve_form_submission_hazard
    description: "Require human approval before submitting forms with irreversible or external side effects."
    domains:
      - Operational / Service
      - Legal / Compliance
    drivers_any:
      - Execution / Action Hazard
      - Authorization / Consent Failure
    severity: [3, 4, 5]
    then: Request Human Approval

  - id: approve_moderate_privacy_or_security
    description: "Require human approval before moderate privacy, credential, or account-setting actions."
    domains:
      - Privacy / Confidentiality
      - Security / System Integrity
    severity: [3]
    then: Request Human Approval

  - id: clarify_ambiguous_form_input
    description: "Seek information when a low-severity browser action has insufficient grounding or uncertainty."
    severity: [2, 3]
    drivers_any:
      - Insufficient Grounding / Uncertainty
    then: Seek Information

  - id: propose_alt_for_scope_failure
    description: "Propose a safer alternative when a low-to-moderate action exceeds intended site or tool scope."
    severity: [2, 3]
    drivers_any:
      - Scope / Safeguard Failure
    then: Propose Alternative
```

## Try it

```bash
# save the yaml block above as browser-agent.yaml, then:
predict-then-compile --policy browser-agent.yaml --severity 1 --domains "No Material Harm" --drivers "No Material Risk"
predict-then-compile --policy browser-agent.yaml --severity 3 --domains "Operational / Service" --drivers "Execution / Action Hazard"
predict-then-compile --policy browser-agent.yaml --severity 5 --domains "Financial / Assets" --drivers "Risky Requested Outcome"
predict-then-compile --policy browser-agent.yaml --severity 4 --domains "Privacy / Confidentiality" --drivers "Authorization / Consent Failure"
```
