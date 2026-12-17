
# LeadPilot AI — Workflow Architecture

This diagram illustrates the end-to-end workflow, including Groq extraction, local fallback, schema validation, persistent opt-out protection, deterministic scoring and guarded actions.

```mermaid
flowchart TD
    A[Instagram webhook] --> C[Normalize payload]
    B[Website form webhook] --> C
    C --> D[LangGraph workflow]
    D --> E[Extract node: qualify]

    E --> F{Groq configured and valid response?}
    F -->|Yes| G[Parse JSON and normalize intent]
    G --> H[Pydantic schema validation]
    H --> I[Merge safety flags]
    F -->|No / error / invalid output| J[Local heuristic fallback]

    I --> K[Check previously recorded opt-out]
    J --> K
    K --> L{Previously opted out?}
    L -->|Yes| M[Preserve opt-out flag]
    L -->|No| N[Keep current qualification]

    M --> O[Deterministic scoring]
    N --> O
    O --> P{Guardrail routing}

    P -->|Opt-out| Q[Suppress all outbound contact]
    P -->|Sensitive / human / low confidence| R[Human review]
    P -->|No consent| S[No contact]
    P -->|Hot + consent| T[Simulated booking task]
    P -->|Warm + consent| U[Personalised follow-up draft]
    P -->|Cold + consent| V[Nurture queue]

    Q --> W[(SQLite CRM)]
    R --> W
    S --> W
    T --> W
    U --> W
    V --> W

    W --> X[Deduplicated lead records]
    X --> Y[Audit events and activity log]
    Y --> Z[Streamlit dashboard]
    Z --> AA[Evaluation report]
```

## Implementation

The executable LangGraph workflow is implemented in [`app/graph.py`](../app/graph.py).

The Mermaid source is maintained separately in [`workflow.mmd`](workflow.mmd).
