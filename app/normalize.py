from .schemas import LeadInput

def normalize_instagram(p: dict) -> LeadInput:
    user = p.get("user") or {}
    return LeadInput(
        source="instagram", external_id=str(p.get("message_id") or p.get("id") or "") or None,
        name=p.get("name") or user.get("username") or user.get("full_name"),
        email=p.get("email"), phone=p.get("phone"),
        message=p.get("message") or p.get("text") or "",
        budget=p.get("budget"), timeline=p.get("timeline"),
        consent=bool(p.get("consent", p.get("marketing_consent", False))),
        metadata={"platform": "instagram", "username": user.get("username")}
    )

def normalize_website(p: dict) -> LeadInput:
    return LeadInput(
        source="website", external_id=str(p.get("submission_id") or p.get("id") or "") or None,
        name=p.get("full_name") or p.get("name"),
        email=p.get("email_address") or p.get("email"),
        phone=p.get("phone_number") or p.get("phone"),
        message=p.get("message") or p.get("requirements") or "",
        budget=p.get("budget") or p.get("budget_amount"),
        timeline=p.get("timeline") or p.get("purchase_timeline"),
        consent=bool(p.get("consent", p.get("marketing_consent", False))),
        metadata={"platform": "website", "form_name": p.get("form_name")}
    )
