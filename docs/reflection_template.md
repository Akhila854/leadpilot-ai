# Engineering Reflection — LeadPilot AI

I used an AI coding assistant to accelerate project scaffolding, review implementation choices, and troubleshoot development issues. I reviewed and executed the implementation, tested its behavior, and remain responsible for the final design decisions and technical explanation.

One of my most important design decisions was separating language understanding from business decision-making. The LLM extracts structured lead information, Pydantic validates the output, and deterministic business rules calculate the lead score. This makes qualification more explainable and prevents the model from independently deciding which leads receive priority.

During integration testing, I encountered two issues. First, the initially configured Groq model was unavailable to my account, so I switched to a supported model and verified the API connection. Second, the model returned `request_quote` instead of the canonical schema value `requesting_quote`. I added an explicit normalisation step before Pydantic validation rather than weakening the schema. These issues reinforced the importance of validating real provider responses instead of assuming that structured output will always match the expected contract.

I also implemented a local heuristic fallback so that lead intake can continue when the LLM provider is unavailable or returns invalid output. Safety decisions are handled through explicit guardrails, including consent checks, opt-out suppression, human handover for sensitive or human-requested cases, and manual review when extraction confidence is low. Outbound actions remain simulated.

The evaluation uses 36 synthetic examples. The improved scoring configuration achieved 86.1% accuracy compared with 83.3% for the baseline. The evaluation also exposed a weakness: some Warm leads were classified as Cold. This showed me that overall accuracy alone can hide class-specific weaknesses and that borderline cases need more careful evaluation.

My main learning was that building an agentic workflow involves more than connecting an LLM to an API. Reliable systems need clear data contracts, deterministic decision boundaries, failure handling, safety controls, traceability, and measurable evaluation.

Before production deployment, I would evaluate the system on a larger, representative dataset with human-reviewed labels, improve Warm-lead recall, strengthen identity resolution and tenant isolation, and add authentication, rate limiting, monitoring, and operational review procedures.