
import asyncio
import json

import pandas as pd
import streamlit as st

from app.db import init_db, list_leads, stats
from app.graph import process_lead
from app.schemas import LeadInput

st.set_page_config(
    page_title="LeadPilot AI CRM",
    page_icon="🎯",
    layout="wide"
)

init_db()

st.title("🎯 LeadPilot AI — CRM Dashboard")
st.caption(
    "Demo CRM. All actions are simulated; no real messages are sent."
)

# Lead submission form
st.subheader("Capture a new lead")

with st.form("lead_capture_form"):
    source = st.selectbox(
        "Lead source",
        ["instagram", "website"]
    )

    name = st.text_input("Full name")
    email = st.text_input("Email address")
    phone = st.text_input("Phone number (optional)")
    external_id = st.text_input("External lead ID (optional)")

    message = st.text_area("Lead message")

    budget = st.number_input(
        "Budget (enter 0 if unknown)",
        min_value=0.0,
        step=500.0
    )

    timeline = st.text_input(
        "Purchase timeline (e.g. this week, next month)"
    )

    consent = st.checkbox(
        "The lead has given consent to be contacted"
    )

    submitted = st.form_submit_button(
        "Process lead",
        type="primary"
    )

if submitted:
    if not name.strip() or not message.strip():
        st.error("Please enter the lead's name and message.")
    else:
        try:
            lead = LeadInput(
                source=source,
                external_id=external_id.strip() or None,
                name=name.strip(),
                email=email.strip() or None,
                phone=phone.strip() or None,
                message=message.strip(),
                budget=budget if budget > 0 else None,
                timeline=timeline.strip() or None,
                consent=consent
            )

            with st.spinner("Qualifying and processing lead..."):
                result = asyncio.run(process_lead(lead))

            st.success("Lead processed successfully!")

            st.write("### Processing result")
            st.json({
                "lead_id": result.get("lead_id"),
                "duplicate": result.get("duplicate"),
                "provider": result.get("provider"),
                "qualification": result["qualification"].model_dump(),
                "scoring": result["scoring"].model_dump(),
                "action": result["action"],
                "action_detail": result["action_detail"],
                "status": result["status"]
            })

        except Exception as e:
            st.error(f"Lead processing failed: {e}")

# CRM overview
st.divider()
st.subheader("CRM Overview")

s = stats()

a, b, c, d = st.columns(4)
a.metric("Total leads", s["total"])
b.metric("Hot", s["Hot"])
c.metric("Warm", s["Warm"])
d.metric("Cold", s["Cold"])

rows = list_leads(500)

if not rows:
    st.info("No leads yet. Submit a lead using the form above.")
else:
    data = []

    for r in rows:
        q = json.loads(r["qualification_json"])
        sc = json.loads(r["score_json"])

        data.append({
            "ID": r["id"],
            "Name": r["name"],
            "Email": r["email"],
            "Source": r["source"],
            "Category": sc["category"],
            "Score": sc["score"],
            "Intent": q["intent"],
            "Action": r["action"],
            "Status": r["status"]
        })

    df = pd.DataFrame(data)

    cats = st.multiselect(
        "Filter category",
        ["Hot", "Warm", "Cold"],
        default=["Hot", "Warm", "Cold"]
    )

    st.dataframe(
        df[df["Category"].isin(cats)],
        width="stretch",
        hide_index=True
    )

    st.subheader("Inspect a lead")

    lead_ids = [r["id"] for r in rows]

    lid = st.selectbox(
        "Select lead ID",
        lead_ids
    )

    item = next(
        (x for x in rows if x["id"] == lid),
        None
    )

    if item:
        st.json({
            "qualification": json.loads(item["qualification_json"]),
            "score": json.loads(item["score_json"]),
            "payload": json.loads(item["raw_json"]),
            "action": item["action"],
            "status": item["status"]
        })
