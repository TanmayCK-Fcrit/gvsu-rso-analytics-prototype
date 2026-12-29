# GVSU Student Org Funding & Engagement Dashboard (Prototype)

An interactive Streamlit prototype designed to illustrate how automated analytics can support **LakerLink** database tracking, **Ignite/ReIgnite** officer training compliance, and **Student Senate Allocations** funding reports.

> **Disclaimer:** Built with 100% synthetic/mock data (`rso_sample_data.csv`) strictly for portfolio demonstration. No confidential or official GVSU records are used.

## Features
- **At-a-Glance KPIs:** Active RSOs, pending renewals, funding approval ratio, and training completion rate.
- **Interactive Filtering:** Slice by organization category, LakerLink status, and officer training completion.
- **Decision-Ready Charts:** Funding Requested vs. Approved by category, Events vs. Attendance scatter plot, and Renewal/Training status breakdown.
- **Outreach Export:** One-click CSV download of organizations needing renewal or training follow-up.

## Run Locally
```powershell
pip install -r requirements.txt
streamlit run app.py