import json
import streamlit as st
import pandas as pd
from app.db import init_db, list_leads, stats
st.set_page_config(page_title="LeadPilot AI CRM",page_icon="🎯",layout="wide")
init_db()
st.title("🎯 LeadPilot AI — CRM Dashboard")
st.caption("Demo CRM. All actions are simulated; no real messages are sent.")
s=stats()
a,b,c,d=st.columns(4)
a.metric("Total leads",s["total"]); b.metric("Hot",s["Hot"]); c.metric("Warm",s["Warm"]); d.metric("Cold",s["Cold"])
rows=list_leads(500)
if not rows: st.info("No leads yet. Start the API and submit a sample in /docs.")
else:
    data=[]
    for r in rows:
        q=json.loads(r["qualification_json"]); sc=json.loads(r["score_json"])
        data.append({"ID":r["id"],"Name":r["name"],"Email":r["email"],"Source":r["source"],
          "Category":sc["category"],"Score":sc["score"],"Intent":q["intent"],"Action":r["action"],"Status":r["status"]})
    df=pd.DataFrame(data)
    cats=st.multiselect("Filter category",["Hot","Warm","Cold"],default=["Hot","Warm","Cold"])
    st.dataframe(df[df.Category.isin(cats)],use_container_width=True,hide_index=True)
    lid=st.number_input("Inspect lead ID",min_value=1,step=1)
    item=next((x for x in rows if x["id"]==lid),None)
    if item:
        st.json({"qualification":json.loads(item["qualification_json"]),"score":json.loads(item["score_json"]),"payload":json.loads(item["raw_json"])})
