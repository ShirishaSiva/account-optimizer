# Cloud Cost Advisor

A read-only, agent-style cloud cost advisor. The first version provides an interactive local demo and a transparent recommendation engine; cloud account integrations are intentionally staged behind least-privilege provider modules.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## What it does

- Explains and ranks savings recommendations with evidence and confidence.
- Demo mode uses sample inventory; it does not connect to cloud accounts or make changes.
- AWS integration is a next milestone. Use a dedicated read-only role and Cost Explorer/CloudWatch access; never paste keys into the app.

## Safety

The advisor is read-only. Recommendations such as stopping instances or deleting storage require a human to review and execute separately. Estimates are indicative, not guaranteed.

## Roadmap

1. AWS inventory, CloudWatch metrics, and billing evidence.
2. Google Cloud and Azure provider modules.
3. Persisted reports, account management, and deployment hardening.

## Deploy

Deploy the Streamlit app to a hosting service from this GitHub repository. Configure any future cloud credentials as managed secrets and use read-only identities.
