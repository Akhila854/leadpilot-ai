from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from .schemas import LeadInput
from .qualifier import qualify
from .scoring import score_lead
from .actions import route_action
from .db import save_lead
from .db import save_lead, has_opted_out


class State(TypedDict, total=False):
    lead: LeadInput
    qualification: object
    scoring: object
    action: str
    action_detail: str
    status: str
    lead_id: int
    duplicate: bool
    provider: str

async def extract_node(s):
    q, provider = await qualify(s["lead"])

    # A previously recorded opt-out takes precedence over a later webhook.
    if has_opted_out(s["lead"]):
        q = q.model_copy(update={"opt_out": True})

    return {"qualification": q, "provider": provider}

def score_node(s):
    return {"scoring":score_lead(s["lead"],s["qualification"])}

def route_node(s):
    a,d,status = route_action(s["lead"],s["qualification"],s["scoring"])
    return {"action":a,"action_detail":d,"status":status}

def persist_node(s):
    lid, dup = save_lead(s["lead"],s["qualification"],s["scoring"],s["action"],s["status"])
    return {"lead_id":lid,"duplicate":dup}

g = StateGraph(State)
g.add_node("extract",extract_node)
g.add_node("score",score_node)
g.add_node("route",route_node)
g.add_node("persist",persist_node)
g.add_edge(START,"extract")
g.add_edge("extract","score")
g.add_edge("score","route")
g.add_edge("route","persist")
g.add_edge("persist",END)
workflow = g.compile()

async def process_lead(lead):
    return await workflow.ainvoke({"lead":lead})
