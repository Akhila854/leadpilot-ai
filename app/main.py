from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .schemas import LeadInput, LeadResult
from .normalize import normalize_instagram, normalize_website
from .db import init_db, list_leads, stats, log_error
from .graph import process_lead

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(title="LeadPilot AI", version="1.0.0", lifespan=lifespan)

@app.get("/")
def home():
    return {"service":"LeadPilot AI","status":"running","docs":"/docs"}

@app.get("/health")
def health():
    return {"status":"ok"}

async def run(lead):
    try:
        r = await process_lead(lead)
        return LeadResult(lead_id=r.get("lead_id"),duplicate=r.get("duplicate",False),source=lead.source,
            qualification=r["qualification"],scoring=r["scoring"],action=r["action"],
            action_detail=r["action_detail"],status=r["status"])
    except Exception as e:
        try:
            log_error(e)
        except Exception:
            pass
        raise HTTPException(
            status_code=500,
            detail="Lead processing failed. The error has been recorded where possible."
        )

@app.post("/webhooks/instagram",response_model=LeadResult)
async def instagram(payload:dict):
    return await run(normalize_instagram(payload))

@app.post("/webhooks/website",response_model=LeadResult)
async def website(payload:dict):
    return await run(normalize_website(payload))

@app.post("/leads",response_model=LeadResult)
async def create_lead(lead:LeadInput):
    return await run(lead)

@app.get("/leads")
def leads(limit:int=100):
    return list_leads(max(1,min(limit,500)))

@app.get("/metrics")
def metrics():
    return stats()
