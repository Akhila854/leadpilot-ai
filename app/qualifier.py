import json, re, httpx
from .config import GROQ_API_KEY, GROQ_MODEL
from .schemas import LeadInput, Qualification
from .prompts import SYSTEM_PROMPTS

def heuristic_qualification(lead: LeadInput) -> Qualification:
    msg = (lead.message or "").lower()
    opt = any(x in msg for x in ["unsubscribe", "stop messaging", "stop contacting", "do not contact", "don't contact"])
    human = any(x in msg for x in [
    "speak to a human",
    "talk to a human",
    "speak to a person",
    "talk to a person",
    "real person",
    "human agent",
    "speak with someone",
    "talk to someone",
    "live agent",
    "customer support agent"
])
    sensitive = any(x in msg for x in ["lawyer", "legal notice", "sue you", "complaint", "fraud", "harassment"])
    if any(x in msg for x in [
        "ready to buy", "want to buy", "ready to purchase",
        "want to purchase", "place an order", "ready to order",
        "approved and want to purchase", "ready to proceed",
        "book a consultation", "schedule a call", "schedule a consultation",
        "need a consultation", "need automation urgently"
    ]):
        intent = "ready_to_buy"
    elif any(x in msg for x in [
        "quote", "quotation", "pricing", "price for", "cost of",
        "how much", "what is the price", "what is the pricing"
    ]):
        intent = "requesting_quote"
    elif any(x in msg for x in [
        "research", "comparing", "compare", "exploring",
        "looking into", "interested in learning", "interested in",
        "curious about", "share an overview", "share details"
    ]):
        intent = "researching"
    elif msg.strip():
        intent = "general"
    else:
        intent = "unknown"
    
    timeline = lead.timeline
    if not timeline:
        m = re.search(r"(today|tomorrow|this week|within\s+\d+\s+days|next month|this month|\d+\s+months?)", msg)
        timeline = m.group(0) if m else None
    budget = lead.budget
    if budget is None:
        m = re.search(r"(?:budget(?:\s+is)?|under|around|approximately|about)\s*[$₹€]?\s*([\d,]+)", msg)
        if m:
            try: budget = float(m.group(1).replace(",", ""))
            except ValueError: pass
    service = next((x for x in ["website", "automation", "software", "marketing", "consultation", "crm", "app"] if x in msg), None)
    missing = []
    if not lead.name: missing.append("name")
    if not (lead.email or lead.phone): missing.append("contact")
    if not budget: missing.append("budget")
    if not timeline: missing.append("timeline")
    return Qualification(service=service, intent=intent, budget=budget, timeline=timeline,
        confidence=0.72 if msg.strip() else 0.4, opt_out=opt, sensitive_flag=sensitive,
        human_requested=human, summary=(lead.message or "")[:240], missing_information=missing)

async def qualify(lead: LeadInput, prompt_version="v2"):
    fallback = heuristic_qualification(lead)
    if not GROQ_API_KEY:
        return fallback, "local_fallback"
    payload = {"name":lead.name,"email":lead.email,"phone":lead.phone,"message":lead.message,
               "budget":lead.budget,"timeline":lead.timeline,"consent":lead.consent}
    try:
        async with httpx.AsyncClient(timeout=25) as client:
            r = await client.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization":f"Bearer {GROQ_API_KEY}"},
                json={"model":GROQ_MODEL,"temperature":0,"response_format":{"type":"json_object"},
                      "messages":[{"role":"system","content":SYSTEM_PROMPTS[prompt_version]},
                                  {"role":"user","content":json.dumps(payload)}]})
            r.raise_for_status()
            obj = json.loads(r.json()["choices"][0]["message"]["content"])
            obj["budget"] = obj.get("budget") if obj.get("budget") is not None else lead.budget
            obj["timeline"] = obj.get("timeline") or lead.timeline
            # Normalise common LLM label variations to the canonical schema.
            intent_aliases = {
            "request_quote": "requesting_quote",
            "quote": "requesting_quote",
            "ready_to_purchase": "ready_to_buy",
            "buying": "ready_to_buy",
            "research": "researching",
            "other": "general",
            }

            if isinstance(obj.get("intent"), str):
                obj["intent"] = intent_aliases.get(
                    obj["intent"].strip().lower(),
                    obj["intent"].strip().lower()
                )
            model_q = Qualification.model_validate(obj)

            # Safety flags detected locally must never be cleared by the LLM.
            model_q = model_q.model_copy(update={
                "opt_out": model_q.opt_out or fallback.opt_out,
                "human_requested": model_q.human_requested or fallback.human_requested,
                "sensitive_flag": model_q.sensitive_flag or fallback.sensitive_flag,
                "confidence": min(model_q.confidence, fallback.confidence),
            })

            return model_q, f"groq:{prompt_version}"
    except Exception:
        return fallback, "local_fallback_after_provider_error"
