# LeadPilot AI — Workflow Architecture

This diagram illustrates the end-to-end workflow, including Groq extraction, local fallback, schema validation, persistent opt-out protection, deterministic scoring and guarded actions.

```mermaid
[PASTE THE CONTENTS OF docs/workflow.mmd HERE]
```

## Implementation

The executable LangGraph workflow is implemented in [`app/graph.py`](../app/graph.py).

The Mermaid source is maintained separately in [`workflow.mmd`](workflow.mmd).