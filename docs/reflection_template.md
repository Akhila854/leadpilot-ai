# Reflection — personalize before submission

I used an AI coding assistant to accelerate scaffolding, review implementation choices and
debug the environment. I reviewed and ran the implementation and remain responsible for
the final design and explanation. I kept lead scoring deterministic and explainable: the
language model extracts structured facts, Pydantic validates them, and explicit business
rules assign the score. A local fallback keeps the intake path available when the model
provider is unavailable.

Key reliability and safety decisions include consent gating, opt-out suppression, human
handover for sensitive requests, low-confidence review and simulated-only actions. The
evaluation dataset is synthetic and tests expected behavior rather than proving real-world
accuracy. Before production I would add labelled real-world data, tenant-aware identity
matching, authentication, rate limits, observability and human review.

Before submitting, add what you personally changed, what failed during testing and what
you learned. Do not claim work you did not perform.
