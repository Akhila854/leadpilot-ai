# Mini PRD — LeadPilot AI

## Problem
Inbound leads arrive from multiple channels in inconsistent formats. Manual triage creates
delays, duplicate records and unsafe or irrelevant follow-ups.

## Goal
Demonstrate Capture → Qualify → Store → Score → Act using two simulated lead sources,
validated extraction, a deduplicated CRM, explainable scoring and guarded routing.

## Users
Sales operations teams and sales representatives.

## Scope
Instagram-style and website webhooks; canonical Pydantic schema; optional Groq extraction
with local fallback; LangGraph orchestration; SQLite CRM and event history; deterministic
Hot/Warm/Cold scoring; consent and safety overrides; FastAPI; Streamlit; synthetic evaluation.

## Non-goals
No production Meta integration, real email/SMS, real appointment booking, payment processing,
or autonomous handling of legal/complaint cases.


## Success measures

### Assignment acceptance criteria
- Both Instagram-style and website-style webhook payloads are accepted and normalized.
- Invalid structured extraction is rejected or handled through the local fallback.
- Repeat contacts are deduplicated without creating additional CRM records.
- Previously recorded opt-outs remain suppressed across subsequent interactions.
- Sensitive requests, human requests and low-confidence cases are routed for human review.
- No outbound action is triggered without consent.
- Every lead receives an explainable Hot/Warm/Cold score.
- Evaluation covers at least 30 labelled synthetic leads, with class-level metrics, confusion matrices and failure analysis.

### Proposed production targets (not yet validated)
- At least 95% Hot-lead recall on a representative, human-labelled validation dataset.
- 100% opt-out suppression across the safety regression test suite.
- At least 99% successful deduplication across repeated-identity test cases.
- Median processing latency below 5 seconds when using local fallback; measure LLM-enabled latency separately.
- Track human-review acceptance and follow-up conversion rates after production integration.


## Risks and mitigations
LLM hallucination: Pydantic validation and fallback. Prompt injection: treat messages as
untrusted and keep scoring deterministic. Consent ambiguity: default false. Synthetic data
bias: report as internal test performance only. Identity collisions: use manual merge review
and tenant-scoped identity rules in production.

## Future work
Authentication, rate limits, tenant isolation, retention controls, real CRM connectors,
human-review UI, monitoring, and larger human-labelled evaluation data.
