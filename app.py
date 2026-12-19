import streamlit as st
from src.advisor.rules import recommendations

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

items = recommendations()
total = sum(x.monthly_savings for x in items)
annual = total * 12

with st.sidebar:
    st.markdown("### ◈ Cloud Advisor")
    st.caption("COST INTELLIGENCE")
    st.divider()
    st.markdown("**Workspace**")
    st.selectbox("Cloud provider", ["AWS · Demo", "Google Cloud · Planned", "Azure · Planned"], label_visibility="collapsed")
    st.markdown("**Analysis window**")
    st.selectbox("Metrics period", ["Last 30 days", "Last 14 days", "Last 7 days"], label_visibility="collapsed")
    st.divider()
    st.markdown("**Connection status**")
    st.success("Demo environment")
    st.caption("Sample inventory only. No cloud account is connected.")
    st.button("↻  Refresh analysis", use_container_width=True, disabled=True, help="Live analysis will be available after a read-only account connection is configured.")
    st.markdown("<br><span class='muted'>Read-only advisor · v0.1</span>", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
 <div class="eyebrow">CLOUD SPEND OVERVIEW · SAMPLE DATA</div>
 <h1>Find savings with confidence.</h1>
 <p>Practical recommendations backed by usage signals, with a human review before every change.</p>
</div>
""", unsafe_allow_html=True)

if "dismissed" not in st.session_state:
    st.session_state.dismissed = []
visible = [r for r in items if r.resource not in st.session_state.dismissed]
visible_total = sum(x.monthly_savings for x in visible)
high_count = sum(x.confidence == "High" for x in visible)

cols = st.columns(4)
cols[0].metric("Estimated monthly savings", f"${visible_total:,.2f}", "Illustrative")
cols[1].metric("Annualized opportunity", f"${visible_total*12:,.0f}", "At current run rate")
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
        <div class="rec-resource">{rec.resource}</div></div><div class="savings">${rec.monthly_savings:,.2f}<span class="muted"> / mo</span></div></div>
        <span class="pill">AWS · {'Storage' if 'EBS' in rec.title else 'Compute'}</span><span class="pill pill-green">{rec.confidence} confidence</span>
        <p class="muted" style="margin:14px 0 0">{rec.evidence}</p></div>""", unsafe_allow_html=True)
        with st.expander("Review recommendation"):
            st.markdown("**Suggested next step**")
            st.write(rec.action)
            st.caption("Savings estimate is indicative and based on sample data. Validate workload, ownership, and retention requirements.")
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
        st.caption("30-day sample period")
        st.markdown("**Guardrails**")
        st.caption("Recommendations only. No account access or resource changes.")
        st.markdown("**Data quality**")
        st.progress(0.82, text="Sample coverage · 82%")

st.divider()
st.caption("Demo values are illustrative. No cloud account is connected, and this advisor does not modify cloud resources.")
