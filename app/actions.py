def route_action(lead, q, score):
    if q.opt_out:
        return "suppressed", "Opt-out recorded; no outbound message or follow-up.", "suppressed"
    if q.sensitive_flag or q.human_requested:
        return "human_review", "Human handover required; automation paused.", "needs_human"
    if q.confidence < 0.45:
        return "human_review", "Low extraction confidence; manual review required.", "needs_human"
    if not lead.consent:
        return "no_contact", "No consent recorded; no automated outreach.", "no_consent"
    if score.category == "Hot":
        return "booking_request", "Simulated priority consultation booking task.", "queued_simulation"
    if score.category == "Warm":
        return "personalized_follow_up", "Simulated follow-up draft for human approval.", "queued_simulation"
    return "nurture", "Simulated nurture queue; no message is sent.", "queued_simulation"
