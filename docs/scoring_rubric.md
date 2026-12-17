# One-page scoring rubric

The LLM extracts facts only. Final score is deterministic.

| Dimension | Points | Rule |
|---|---:|---|
| Budget signal | 20 | Numeric budget is present |
| Timeline | 0–30 | Today/tomorrow/within 7 days: 30; within 30 days: 25; within 90 days: 15; later: 5; unknown: 0 |
| Intent | 0–25 | Ready to buy: 25; quote: 22; researching: 14; general: 8; unknown: 0 |
| Completeness | 0–15 | Name 5; email 5; phone 5 |

Hot = 70–100, only with recorded consent, a contact channel, and no override.
Warm = 40–69. Cold = 0–39.

Overrides: opt-out → `suppressed`; complaint/legal/human request → `human_review`;
confidence below 0.45 → `human_review`; no consent → `no_contact`.
Duplicates update an existing identity record and log a repeat interaction.
All actions are simulated. No actual outbound message or booking is sent.
