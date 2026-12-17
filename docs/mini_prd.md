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
Both webhook formats work; invalid data is rejected; repeat contacts are deduplicated;
opt-outs never trigger outreach; sensitive/human requests pause automation; every score
has component-level explanations; evaluation includes class metrics and failure cases.

## Risks and mitigations
LLM hallucination: Pydantic validation and fallback. Prompt injection: treat messages as
untrusted and keep scoring deterministic. Consent ambiguity: default false. Synthetic data
bias: report as internal test performance only. Identity collisions: use manual merge review
and tenant-scoped identity rules in production.

## Future work
Authentication, rate limits, tenant isolation, retention controls, real CRM connectors,
human-review UI, monitoring, and larger human-labelled evaluation data.
