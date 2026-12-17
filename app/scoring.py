
from .schemas import LeadInput, Qualification, LeadScore


def timeline_points(value):
    if not value:
        return 0

    v = value.lower()

    if any(x in v for x in [
        "today", "tomorrow", "this week", "within 7", "7 days"
    ]):
        return 30
    if any(x in v for x in [
        "within 30", "this month", "2 weeks", "14 days"
    ]):
        return 25
    if any(x in v for x in [
        "next month", "within 90", "3 months"
    ]):
        return 15
    if any(x in v for x in [
        "later", "6 months", "next year", "12 months"
    ]):
        return 5

    return 10


def score_lead(lead: LeadInput, q: Qualification) -> LeadScore:
    budget = 15 if (q.budget or lead.budget) else 0
    timeline = timeline_points(q.timeline or lead.timeline)

    intent_points = {
        "ready_to_buy": 35,
        "requesting_quote": 25,
        "researching": 15,
        "general": 10,
        "unknown": 0,
    }
    intent = intent_points.get(q.intent, 0)

    completeness = (
        (5 if lead.name else 0)
        + (5 if lead.email else 0)
        + (5 if lead.phone else 0)
    )

    total = min(100, budget + timeline + intent + completeness)

    reasons = [
        f"Budget points: {budget}/15",
        f"Timeline points: {timeline}/30",
        f"Intent points: {intent}/35",
        f"Completeness points: {completeness}/15",
    ]

    guardrails = []

    if q.opt_out:
        guardrails.append("Opt-out: suppress all outbound contact.")
    if q.sensitive_flag or q.human_requested:
        guardrails.append("Sensitive or human request: pause automation.")
    if q.confidence < 0.45:
        guardrails.append("Low confidence: manual review.")

    # Safety signals never become Hot or Warm.
    if (
        q.opt_out
        or q.sensitive_flag
        or q.human_requested
        or q.confidence < 0.45
    ):
        category = "Cold"

    # Distant, low-urgency interest should not be promoted to Warm.
    elif (
        timeline <= 5
        and q.intent not in ("ready_to_buy", "requesting_quote")
    ):
        category = "Cold"

    elif total >= 70 and lead.consent and (lead.email or lead.phone):
        category = "Hot"

    elif total >= 25:
        category = "Warm"

    else:
        category = "Cold"

    return LeadScore(
        score=total,
        category=category,
        components={
            "budget": budget,
            "timeline": timeline,
            "intent": intent,
            "completeness": completeness,
        },
        reasons=reasons,
        guardrails=guardrails,
    )
