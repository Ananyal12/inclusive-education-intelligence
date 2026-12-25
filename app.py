"""Inclusive Education Intelligence Platform."""
import os
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from analytics import load_data, make_database, ranked_comparisons, peer_summary, RANK_SQL
from research import ResearchIndex, load_notes, attendance_notes, generate_answer

st.set_page_config(page_title="Inclusion Analytics", page_icon="📊", layout="wide")
TEAL = "#087F8C"
INDIGO = "#5365A8"
CORAL = "#C25B45"

@st.cache_resource
def prepare():
    frames = load_data()
    engine = make_database(frames)
    ranked = ranked_comparisons(engine)
    index = ResearchIndex(load_notes() + attendance_notes(ranked))
    return frames, ranked, index

frames, ranked, index = prepare()
st.markdown("""
<div style="padding:1.5rem 1.8rem;background:#153D46;border-radius:16px;color:white;margin-bottom:1rem">
<div style="font-size:.8rem;letter-spacing:.13em;color:#9CE1DE">EDUCATION · DATA ANALYTICS</div>
<div style="font-size:2.15rem;font-weight:700;line-height:1.25">Inclusive Education Intelligence</div>
<div style="font-size:1rem;margin-top:.5rem;color:#E1F0F1">Explore attendance gaps, functioning and country context.</div>
</div>
""", unsafe_allow_html=True)
st.caption("UNICEF MICS6 published estimates · World Bank indicators · Historical country comparisons")

countries = sorted(ranked.country.unique())
st.sidebar.header("Analysis filters")
selected = st.sidebar.multiselect("Countries", countries, default=countries)
level = st.sidebar.selectbox("Attendance level", ["Primary", "Lower secondary"])
if not selected:
    st.warning("Select at least one country to explore the analysis.")
    st.stop()
view = ranked[(ranked.country.isin(selected)) & (ranked.level == level)].copy()
stats = peer_summary(view)
overview, country, equity, research, data = st.tabs(
    ["Overview", "Country explorer", "Equity & functioning", "Research assistant", "Data & methods"])

with overview:
    st.subheader(f"{level} attendance gap")
    a, b, c, d = st.columns(4)
    a.metric("Countries", stats["count"])
    b.metric("Mean gap", f'{stats["mean"]:+.1f} pp')
    c.metric("Median gap", f'{stats["median"]:+.1f} pp')
    d.metric("Gap range", f'{stats["range"]:.0f} pp')
    st.caption("Gap = attendance without difficulties minus attendance with difficulties. Means weight countries equally.")
    left, right = st.columns([1.15, 1])
    with left:
        ordered = view.sort_values("gap_pp")
        fig = go.Figure(go.Bar(x=ordered.gap_pp, y=ordered.country, orientation="h",
            marker_color=[CORAL if v > 0 else TEAL for v in ordered.gap_pp],
            text=[f"{v:+.0f} pp" for v in ordered.gap_pp], textposition="auto",
            customdata=ordered[["survey_year", "with_difficulties", "without_difficulties"]],
            hovertemplate="%{y}<br>Gap: %{x} pp<br>Survey: %{customdata[0]}<br>With: %{customdata[1]}%<br>Without: %{customdata[2]}%<extra></extra>"))
        fig.update_layout(title="Attendance gaps by country", xaxis_title="Percentage points",
                          yaxis_title=None, height=410, margin=dict(l=10, r=25, t=45, b=35))
        fig.add_vline(x=0, line_color="#888")
        st.plotly_chart(fig)
    with right:
        long = view.melt(id_vars=["country"], value_vars=["with_difficulties", "without_difficulties"],
                         var_name="group", value_name="attendance")
        long["group"] = long.group.map({"with_difficulties":"With difficulties",
                                        "without_difficulties":"Without difficulties"})
        fig = px.bar(long, x="attendance", y="country", color="group", orientation="h",
                     barmode="group", range_x=[0, 100], color_discrete_sequence=[TEAL, INDIGO],
                     labels={"attendance":"Attendance (%)", "country":"Country", "group":"Group"})
        fig.update_layout(title="Attendance by group", height=410, legend_orientation="h",
                          margin=dict(l=10, r=10, t=45, b=35))
        st.plotly_chart(fig)
    st.subheader("Economic context")
    indicator = st.selectbox("World Bank indicator", ["GDP per capita (US$)", "Education spending (% of GDP)"])
    field = "gdp_per_capita_usd" if indicator.startswith("GDP") else "education_spending_pct_gdp"
    context = view.dropna(subset=[field])
    if len(context):
        fig = px.scatter(context, x=field, y="gap_pp", text="country", hover_data=["survey_year"],
                         color_discrete_sequence=[TEAL], labels={field:indicator, "gap_pp":"Attendance gap (pp)"})
        fig.update_traces(textposition="top center", marker_size=11)
        st.plotly_chart(fig)
        if len(context) >= 5 and context[field].nunique() > 1 and context.gap_pp.nunique() > 1:
            rho = context[field].rank().corr(context.gap_pp.rank())
            st.metric("Spearman rank correlation", f"{rho:+.2f}", help=f"Based on {len(context)} countries with available values.")
    else:
        st.info("No matching World Bank values for this selection.")
    st.caption("World Bank values use the survey end year. Country-level associations are descriptive and cannot establish causation.")
    with st.expander("Country ranking table"):
        st.caption("Ranks use all nine countries within each level, including countries outside the current filter.")
        st.dataframe(view.sort_values("gap_rank"), hide_index=True)

with country:
    st.subheader("Country explorer")
    chosen = st.selectbox("Explore a country", sorted(selected))
    row = view[view.country == chosen].iloc[0]
    a, b, c = st.columns(3)
    a.metric("With difficulties", f"{row.with_difficulties:.0f}%")
    b.metric("Without difficulties", f"{row.without_difficulties:.0f}%")
    c.metric("Gap vs selected mean", f'{row.gap_pp - stats["mean"]:+.1f} pp')
    st.caption(f"{chosen} · Survey {row.survey_year} · {level}")
    comparison = ranked[(ranked.country == chosen)].sort_values("level")
    st.plotly_chart(px.bar(comparison, x="level", y="gap_pp", color="level",
                          color_discrete_sequence=[TEAL, INDIGO],
                          labels={"level":"Education level", "gap_pp":"Gap (pp)"}))
    st.caption("Education levels represent different official age groups. These are not longitudinal transitions.")
    profile = frames["functioning"]
    profile = profile[(profile.country == chosen) & (profile.age == "5-17") & (profile.domain != "Any difficulty")]
    st.subheader("Selected functioning domains · ages 5–17")
    st.plotly_chart(px.bar(profile, x="domain", y="percent", range_y=[0, 100],
                           color_discrete_sequence=[TEAL], labels={"percent":"Children (%)"}))

with equity:
    st.subheader("Demographic and socioeconomic breakdowns")
    st.caption("Share of children aged 5–17 with any reported functional difficulty. These are prevalence estimates.")
    breakdown = st.selectbox("Breakdown", ["Sex", "Residence", "Wealth quintile"])
    groups = {"Sex":["Boys","Girls"], "Residence":["Urban","Rural"],
              "Wealth quintile":["Poorest","Second","Middle","Fourth","Richest"]}[breakdown]
    e = frames["equity"]
    e = e[e.country.isin(selected) & e.group_name.isin(groups)]
    if len(e):
        st.plotly_chart(px.bar(e, x="country", y="percent", color="group_name", barmode="group",
            category_orders={"group_name":groups}, range_y=[0, 100],
            labels={"country":"Country", "percent":"Children (%)", "group_name":"Group"}))
    else:
        st.info("No equity data for the selected countries.")
    st.caption("Ghana is excluded here due to conflicting totals in the source report.")
    st.subheader("Functioning domains")
    age = st.radio("Age group", ["2-4", "5-17"], horizontal=True)
    domain = st.selectbox("Domain", ["Any difficulty", "Learning", "Communicating", "Hearing", "Seeing"])
    f = frames["functioning"]
    f = f[f.country.isin(selected) & (f.age == age) & (f.domain == domain)]
    st.plotly_chart(px.bar(f, x="country", y="percent", range_y=[0, 100],
                           color_discrete_sequence=[TEAL], labels={"percent":"Children (%)"}))
    st.caption("Questions differ by age group. Domain estimates can overlap.")

with research:
    st.subheader("Source-grounded research assistant")
    st.write("Search UNICEF and CDC research notes alongside calculated attendance facts.")
    question = st.text_input("Ask a research question", placeholder="What is the Ghana lower secondary attendance gap?")
    use_llm = False
    if os.environ.get("OPENAI_API_KEY"):
        use_llm = st.checkbox("Generate an answer with OpenAI", help="Sends the question and retrieved notes to OpenAI.")
    else:
        st.caption("Local evidence retrieval works without an API key. Optional LLM generation is available.")
    if question:
        matches = index.search(question)
        if not matches:
            st.info("No matching evidence. Try a country name, attendance, family or Down syndrome.")
        else:
            generated = False
            if use_llm:
                try:
                    st.write(generate_answer(question, matches))
                    st.caption("Verify generated claims against the sources below.")
                    generated = True
                except Exception:
                    st.warning("Generation unavailable. Showing retrieved evidence.")
            if not generated:
                st.markdown("#### Evidence-based answer")
                st.write(matches[0][0]["summary"] + " [1]")
                st.caption("Extractive answer from the highest-ranked passage.")
            st.markdown("#### Retrieved evidence")
            for i, (note, score) in enumerate(matches, 1):
                with st.expander(f'[{i}] {note["title"]}', expanded=i == 1):
                    st.write(note["summary"])
                    st.markdown(f'[{note["source"]}]({note["url"]})')
                    st.caption(f"Retrieval score {score:.3f} · Hybrid text and latent-vector similarity")

with data:
    st.subheader("Analytical dataset")
    st.dataframe(view, hide_index=True)
    st.download_button("Download filtered analysis", view.to_csv(index=False), "inclusion_analysis.csv", "text/csv")
    with st.expander("SQL transformation and ranking"):
        st.code(RANK_SQL, language="sql")
    with st.expander("Data quality and coverage"):
        quality = []
        for name, frame in frames.items():
            quality.append({"table": name, "rows": len(frame),
                            "countries": frame.country.nunique(),
                            "missing_cells": int(frame.isna().sum().sum())})
        st.dataframe(quality, hide_index=True)
        st.caption("Missing World Bank values remain missing and are excluded from the relevant chart.")
    table = st.selectbox("Source table", list(frames))
    st.dataframe(frames[table], hide_index=True)
    st.download_button("Download source table", frames[table].to_csv(index=False), f"{table}.csv", "text/csv")
    st.markdown("[UNICEF report](https://www.unicef.org/wca/media/8151/file/In-pursuit-of-education-for-all-full-report-EN.pdf) · [World Bank indicators](https://data.worldbank.org/)")
    st.caption("Survey estimates do not identify Down syndrome or measure healthcare access. See docs/data.md for limitations.")
