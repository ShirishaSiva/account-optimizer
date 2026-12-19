import streamlit as st
from src.advisor.rules import recommendations, aws_recommendations
from src.providers.aws import get_session, account_identity, scan_region

st.set_page_config(page_title="Cloud Cost Advisor", page_icon="◈", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#172b4d; --muted:#64748b; --line:#e7edf3; --canvas:#f6f8fb; --blue:#2457a7; --green:#138a65; }
.stApp { background:var(--canvas); color:var(--ink); font-family:'DM Sans',sans-serif; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; letter-spacing:-.03em; color:var(--ink); }
.block-container { max-width:1440px; padding-top:2.2rem; padding-bottom:3rem; }
[data-testid="stSidebar"] { background:#fff; border-right:1px solid var(--line); }
[data-testid="stMetric"] { background:white; border:1px solid var(--line); padding:18px 20px; border-radius:14px; box-shadow:0 2px 8px #16365c08; }
[data-testid="stMetricLabel"] { color:var(--muted); font-size:.82rem; }
[data-testid="stMetricValue"] { color:var(--ink); font-family:'Manrope',sans-serif; }
.hero { background:linear-gradient(115deg,#173b70,#285ca5); border-radius:18px; padding:28px 32px; color:white; margin:8px 0 22px; box-shadow:0 12px 28px #183e701c; }
.hero h1 { color:white !important; margin:0 0 6px; font-size:2rem; }
.hero p { color:#dce8f8; margin:0; }
.eyebrow { text-transform:uppercase; letter-spacing:.12em; font-size:.7rem; font-weight:700; color:#a9c6ed; margin-bottom:9px; }
.section-note { color:var(--muted); margin-top:-12px; margin-bottom:20px; }
.rec-card { background:white; border:1px solid var(--line); border-radius:14px; padding:20px 22px; margin:0 0 12px; box-shadow:0 2px 8px #16365c07; }
.rec-top { display:flex; justify-content:space-between; align-items:flex-start; gap:16px; }
.rec-title { font-family:'Manrope',sans-serif; font-size:1.02rem; font-weight:700; color:var(--ink); }
.rec-resource { color:var(--muted); font-size:.82rem; margin-top:4px; }
.savings { color:var(--green); font-family:'Manrope',sans-serif; font-size:1.08rem; font-weight:800; white-space:nowrap; }
.pill { display:inline-block; border-radius:99px; background:#edf4ff; color:#285ca5; font-size:.72rem; font-weight:700; padding:5px 10px; margin:12px 6px 0 0; }
.pill-green { background:#e9f7f1; color:#138a65; }
.muted { color:var(--muted); font-size:.9rem; }
.stButton button { border-radius:9px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ◈ Cloud Advisor")
    st.caption("COST INTELLIGENCE")
    st.divider()
    st.markdown("**Workspace**")
    provider = st.selectbox("Cloud provider", ["Demo data", "AWS · Read-only"], label_visibility="collapsed")
    profile = st.text_input("AWS profile name (optional)", placeholder="default", help="Uses the AWS SDK credential chain. Leave blank to use environment, role, or default profile credentials.") if provider.startswith("AWS") else ""
    region = st.text_input("AWS region", value="us-east-1", help="Run an analysis once per region. This first version scans one region at a time.") if provider.startswith("AWS") else ""
    days = st.selectbox("Metrics period", [7, 14, 30], index=1, format_func=lambda n: f"Last {n} days")
    st.divider()
    st.markdown("**Connection status**")
    st.success("AWS scan ready" if provider.startswith("AWS") else "Demo environment")
    st.caption("Read-only API calls. No access keys are entered or stored in this app.")
    if st.button("↻  Analyze AWS region", use_container_width=True, disabled=not provider.startswith("AWS")):
        try:
            session = get_session(profile, region)
            identity = account_identity(session)
            live_instances, live_volumes = scan_region(session, region, days)
            st.session_state.aws_findings = aws_recommendations(live_instances, live_volumes)
            st.session_state.aws_summary = {"account": identity.get("Account"), "region": region, "instances": len(live_instances), "volumes": len(live_volumes), "days": days}
            st.session_state.dismissed = []
        except Exception as exc:
            st.error(f"AWS read failed: {exc}")
    st.markdown("<br><span class='muted'>Read-only advisor · v0.2</span>", unsafe_allow_html=True)

live = provider.startswith("AWS") and "aws_findings" in st.session_state
items = st.session_state.aws_findings if live else recommendations()
summary = st.session_state.get("aws_summary", {}) if live else {}

st.markdown("""
<div class="hero">
 <div class="eyebrow">CLOUD SPEND OVERVIEW · {'LIVE AWS INVENTORY' if live else 'SAMPLE DATA'}</div>
 <h1>Find savings with confidence.</h1>
 <p>Practical recommendations backed by usage signals, with a human review before every change.</p>
</div>
""", unsafe_allow_html=True)

if live:
    st.info(f"Read-only scan · Account {summary.get('account')} · {summary.get('region')} · {summary.get('instances')} running instances · {summary.get('volumes')} unattached volumes · {summary.get('days')}-day metric window")

if "dismissed" not in st.session_state:
    st.session_state.dismissed = []
visible = [r for r in items if r.resource not in st.session_state.dismissed]
visible_total = sum(x.monthly_savings for x in visible)
high_count = sum(x.confidence == "High" for x in visible)

cols = st.columns(4)
cols[0].metric("Estimated monthly savings", f"${visible_total:,.2f}" if not live else "Needs pricing", "Illustrative" if not live else "No price assumptions")
cols[1].metric("Annualized opportunity", f"${visible_total*12:,.0f}" if not live else "Not estimated", "At current run rate" if not live else "Validate region and usage")
cols[2].metric("Recommendations", len(visible), "Across 2 categories")
cols[3].metric("High confidence", high_count, "Evidence strength")

left, right = st.columns([1.8, 1], gap="large")
with left:
    st.markdown("## Recommendations")
    st.markdown("<div class='section-note'>Prioritized by estimated savings. Review each finding before taking action.</div>", unsafe_allow_html=True)
    f1, f2 = st.columns([1, 1])
    category = f1.selectbox("Category", ["All recommendations", "Compute", "Storage"])
    sort = f2.selectbox("Sort by", ["Savings · high to low", "Confidence"])
    filtered = visible if category == "All recommendations" else [r for r in visible if ("EBS" in r.title if category == "Storage" else "EBS" not in r.title)]
    if sort == "Confidence":
        filtered = sorted(filtered, key=lambda r: (r.confidence != "High", -r.monthly_savings))
    for i, rec in enumerate(filtered):
        st.markdown(f"""
        <div class="rec-card"><div class="rec-top"><div><div class="rec-title">{rec.title}</div>
        <div class="rec-resource">{rec.resource}</div></div><div class="savings">{'Review' if live else f'${rec.monthly_savings:,.2f} / mo'}</div></div>
        <span class="pill">AWS · {'Storage' if 'EBS' in rec.title else 'Compute'}</span><span class="pill pill-green">{rec.confidence} confidence</span>
        <p class="muted" style="margin:14px 0 0">{rec.evidence}</p></div>""", unsafe_allow_html=True)
        with st.expander("Review recommendation"):
            st.markdown("**Suggested next step**")
            st.write(rec.action)
            st.caption("Live AWS findings do not include savings estimates. Validate workload, ownership, pricing, and retention requirements.")
            if st.button("Dismiss from this view", key=f"dismiss-{i}-{rec.resource}"):
                st.session_state.dismissed.append(rec.resource)
                st.rerun()
    if not filtered:
        st.info("No recommendations match these filters.")

with right:
    st.markdown("## Advisor")
    st.markdown("<div class='section-note'>Ask about the findings and what to validate.</div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("**◈ Cost assistant**")
        st.caption("Grounded in the recommendations shown on this page")
        question = st.chat_input("Ask about a recommendation")
        if question:
            st.chat_message("user").write(question)
            top = max(visible, key=lambda r: r.monthly_savings) if visible else None
            if top:
                answer = f"The largest current opportunity is **{top.title}**, estimated at **${top.monthly_savings:,.2f}/month**. {top.evidence} Before acting, validate the workload and resource owner."
            else:
                answer = "There are no active recommendations in this view."
            st.chat_message("assistant").write(answer)
        else:
            st.markdown("<div class='muted'>Try asking:</div>", unsafe_allow_html=True)
            st.markdown("• Which finding has the strongest evidence?  \n• What should I validate before resizing?  \n• How much could I save annually?")
    st.markdown("### Analysis notes")
    with st.container(border=True):
        st.markdown("**Evidence window**")
        st.caption(f"{summary.get('days', 30)}-day window" if live else "30-day sample period")
        st.markdown("**Guardrails**")
        st.caption("AWS inventory and metrics are read-only. This app cannot modify resources.")
        st.markdown("**Data quality**")
        st.progress(0.82, text="Sample coverage · 82%")

st.divider()
st.caption("Live mode reads AWS inventory and CloudWatch CPU metrics only. Demo values are illustrative. No resource changes are made.")
