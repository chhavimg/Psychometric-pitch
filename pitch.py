import streamlit as st
import time
import random
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(page_title="Psychometric Transformation Pitch", layout="wide")

# ---------------------------
# Session state for slide flow
# ---------------------------
if "step" not in st.session_state:
    st.session_state.step = 0

def next_step():
    st.session_state.step = min(st.session_state.step + 1, 7)

def prev_step():
    st.session_state.step = max(st.session_state.step - 1, 0)

# ---------------------------
# Styling helpers
# ---------------------------
def callout(kind, title, body):
    colors = {
        "red": ("#ffe6e6", "#b00020"),
        "green": ("#e8fff0", "#007a2f"),
        "blue": ("#e9f2ff", "#0b4ea2"),
        "yellow": ("#fff8e1", "#8a6d00"),
    }
    bg, accent = colors.get(kind, colors["blue"])
    st.markdown(
        f"""
        <div style="background:{bg}; border-left:6px solid {accent};
        padding:14px 14px; border-radius:10px; margin:10px 0;">
        <div style="font-weight:800; font-size:16px; color:{accent};">{title}</div>
        <div style="font-size:14px; margin-top:6px;">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def slack_bubble(user, msg, ts=None):
    if ts is None:
        ts = time.strftime("%H:%M")
    st.markdown(
        f"""
        <div style="border:1px solid #2e2e2e22; border-radius:12px; padding:10px 12px; margin:8px 0; background:#ffffff;">
            <div style="font-weight:700; font-size:14px;">{user}
                <span style="color:#666; font-weight:400; font-size:12px; margin-left:8px;">{ts}</span>
            </div>
            <div style="font-size:14px; margin-top:4px;">{msg}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

def timeline_compression(before_days=3, after_minutes=20):
    # Visual "time compression" bar
    df = pd.DataFrame({
        "state": ["Before (manual)", "After (automated)"],
        "value": [before_days * 24 * 60, after_minutes],  # minutes
    })
    chart = alt.Chart(df).mark_bar().encode(
        x=alt.X("value:Q", title="Time to produce insights (minutes)"),
        y=alt.Y("state:N", sort=None, title=""),
    ).properties(height=120)
    st.altair_chart(chart, use_container_width=True)

def workflow_nodes(before=True):
    np.random.seed(10 if before else 20)
    n = 18 if before else 10
    labels_before = [
        "Raw Data", "Codeframe", "Cleaning (R)", "Validation", "Excluded Data",
        "Pattern Check (R)", "Binary Scoring", "CTT Summary", "Option Freq",
        "LO Insights", "Grade Insights", "Rasch (TAM)", "Fit Flags",
        "Content Review", "Reporting Pack", "PM Confirmation", "v2", "v3"
    ]
    labels_after = [
        "Raw + Codeframe", "Unified Run ID", "Cleaning+Validation",
        "Malpractice Flags", "Scoring", "CTT+Options", "Rasch (TAM)",
        "Review Dashboard", "Approval", "Reporting Pack"
    ]
    labels = labels_before[:n] if before else labels_after[:n]

    df = pd.DataFrame({"id": labels})
    if before:
        df["x"] = np.random.uniform(0, 100, size=len(df))
        df["y"] = np.random.uniform(0, 100, size=len(df))
    else:
        df["x"] = np.linspace(5, 95, len(df))
        df["y"] = 50 + np.sin(np.linspace(0, 2*np.pi, len(df))) * 8
    return df

def draw_network(before=True):
    node_df = workflow_nodes(before=before)

    # make random edges for chaos
    np.random.seed(7 if before else 8)
    edges = []
    ids = node_df["id"].tolist()
    if before:
        for _ in range(26):
            s, t = np.random.choice(ids, 2, replace=False)
            edges.append((s, t))
    else:
        for i in range(len(ids)-1):
            edges.append((ids[i], ids[i+1]))

    pos = {row["id"]: (row["x"], row["y"]) for _, row in node_df.iterrows()}
    edge_df = pd.DataFrame([{
        "x1": pos[s][0], "y1": pos[s][1], "x2": pos[t][0], "y2": pos[t][1]
    } for s, t in edges])

    line_chart = alt.Chart(edge_df).mark_rule(opacity=0.25).encode(
        x="x1:Q", y="y1:Q", x2="x2:Q", y2="y2:Q"
    )
    node_chart = alt.Chart(node_df).mark_circle(size=260).encode(
        x="x:Q", y="y:Q", tooltip=["id:N"]
    )
    text_chart = alt.Chart(node_df).mark_text(align="left", dx=10, dy=-10, fontSize=12).encode(
        x="x:Q", y="y:Q", text="id:N"
    )
    st.altair_chart((line_chart + node_chart + text_chart).properties(height=420), use_container_width=True)

def cost_calc():
    st.markdown("Adjust assumptions live during Q&A:")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        hours_before = st.number_input("Hours/cycle (before)", min_value=1.0, value=18.0, step=1.0)
    with c2:
        hours_after = st.number_input("Hours/cycle (after)", min_value=0.5, value=4.0, step=0.5)
    with c3:
        cycles = st.number_input("Cycles/year", min_value=1, value=12, step=1)
    with c4:
        people = st.number_input("People involved", min_value=1, value=4, step=1)
    with c5:
        hourly_cost = st.number_input("₹/hour", min_value=100.0, value=800.0, step=50.0)

    hours_saved = max(0, (hours_before - hours_after) * cycles * people)
    money_saved = hours_saved * hourly_cost

    m1, m2, m3 = st.columns(3)
    m1.metric("Hours saved/year", f"{hours_saved:,.0f}")
    m2.metric("₹ saved/year", f"{money_saved:,.0f}")
    m3.metric("Time-to-insight", "Days → Minutes")

# ---------------------------
# Top Navigation
# ---------------------------
st.title("🎬 Psychometric Workflow Transformation")
st.caption("A guided pitch experience aligned to your 15-minute script (Human-in-the-loop).")

nav = [
    "0. Hook",
    "1. Before: Reality",
    "2. Bottleneck",
    "3. After: Unified Run",
    "4. Human-in-the-Loop",
    "5. Impact",
    "6. Governance",
    "7. Close"
]

colA, colB, colC = st.columns([2, 3, 2])
with colA:
    st.button("⬅ Back", on_click=prev_step, use_container_width=True, disabled=st.session_state.step == 0)
with colB:
    st.progress((st.session_state.step + 1) / len(nav))
    st.markdown(f"**Section:** {nav[st.session_state.step]}")
with colC:
    st.button("Next ➡", on_click=next_step, use_container_width=True, disabled=st.session_state.step == len(nav) - 1)

show_notes = st.toggle("Show speaker notes", value=True)
st.divider()

# ---------------------------
# Sections
# ---------------------------

# 0. Hook
if st.session_state.step == 0:
    callout("blue", "The hook",
            "Psychometric rigor is strong. The operational workflow is fragmented. "
            "This platform compresses technical processing from days to minutes — and elevates human judgement.")
    if show_notes:
        st.markdown("""
**What to say (0:00–1:30):**  
“Today our psychometric methods are sound — but our operations are fragmented.  
Insights take days, not because the math is slow, but because the workflow is.”  
""")
    st.subheader("⏱ Time-to-insight compression (what you’re solving)")
    timeline_compression(before_days=3, after_minutes=20)

# 1. Before: Reality
elif st.session_state.step == 1:
    callout("red", "Before: Days of processing + multiple team handoffs",
            "Cleaning, validation, malpractice checks, scoring, CTT, Rasch, reporting, content review — "
            "run as separate steps with back-and-forth and version confusion.")
    if show_notes:
        st.markdown("""
**What to say (1:30–4:00):**  
“Here’s what typically happens. Same two inputs move across 4 teams.  
This isn’t a workflow — it’s a dependency web.”  
""")
    c1, c2 = st.columns([1.1, 1])
    with c1:
        st.subheader("💬 Team Channel Snapshot")
        msgs = [
            ("PM", "Can we confirm cleaned N? Sample size looks off."),
            ("Reporting", "Need the scored file for LO insights."),
            ("Content", "Which flagged sheet is final? v2 and v3 differ."),
            ("Data", "Re-running TAM due to key mismatch."),
            ("PM", "We need insights by EOD.")
        ]
        for u, m in msgs:
            slack_bubble(u, m)
            time.sleep(0.05)
    with c2:
        st.subheader("🕸 Dependency web")
        draw_network(before=True)

# 2. Bottleneck
elif st.session_state.step == 2:
    callout("yellow", "The bottleneck is orchestration — not psychometrics",
            "Experts spend time on file movement, formatting, re-running, reconciling versions — "
            "instead of interpreting insights.")
    if show_notes:
        st.markdown("""
**What to say (4:00–6:00):**  
“The problem isn’t TAM or CTT. Those work.  
The real bottleneck is orchestration — repeated technical processing and handoffs.”  
""")

    st.subheader("Where expert time gets consumed")
    df = pd.DataFrame({
        "Time spent (illustrative)": [
            "Copying/renaming versions",
            "Manual cleaning & formatting",
            "Pattern checks in separate workbook",
            "Binary scoring stitching",
            "Reconciling outputs across teams",
            "Re-running analysis due to small mismatches"
        ],
        "Impact": ["High", "High", "Medium", "Medium", "High", "Medium"]
    })
    st.dataframe(df, use_container_width=True, hide_index=True)

# 3. After: Unified Run
elif st.session_state.step == 3:
    callout("green", "After: Technical processing compressed to minutes",
            "One upload → one orchestrated run → standardized outputs (CTT, Rasch, flags, LO/grade summaries, reporting pack).")
    if show_notes:
        st.markdown("""
**What to say (6:00–9:00):**  
“We compress technical processing into a single run.  
Same rigor, faster execution: cleaning → validation → malpractice → scoring → CTT → Rasch → summaries.”  
""")

    c1, c2 = st.columns([1.1, 1])
    with c1:
        st.subheader("✅ What happens now (minutes)")
        steps = [
            "Upload raw + codeframe",
            "Automated cleaning + validation",
            "Automated malpractice flagging",
            "Binary scoring + CTT + option frequencies",
            "Rasch (TAM) stats generated",
            "LO + grade summaries produced",
            "Outputs packaged with Run ID"
        ]
        for s in steps:
            st.write("• " + s)
            time.sleep(0.05)
    with c2:
        st.subheader("🧭 Controlled pipeline")
        draw_network(before=False)

# 4. Human-in-the-Loop
elif st.session_state.step == 4:
    callout("blue", "Human-in-the-loop is the design — not an afterthought",
            "The system does not auto-delete. It prepares structured review outputs so humans apply CGI project context and approve final decisions.")
    if show_notes:
        st.markdown("""
**What to say (9:00–11:00):**  
“We didn’t remove human involvement — we repositioned it.  
The system automates repetition; humans apply judgement and CGI context.”  
""")

    a, b = st.columns(2)
    with a:
        st.subheader("⚙ Automated (minutes)")
        st.markdown("""
- Cleaning & validation  
- Pattern analysis / malpractice flags  
- Binary scoring  
- CTT + option frequencies  
- Rasch (TAM) statistics  
- LO & grade summaries  
""")
    with b:
        st.subheader("👤 Human judgement (essential)")
        st.markdown("""
- Confirm exclusions / flagged cases  
- Interpret borderline fit statistics  
- Review distractor behavior  
- Apply CGI situation-level rules  
- Approve final dataset + item decisions  
""")

    st.subheader("✅ Defined next steps for reviewers")
    review_df = pd.DataFrame({
        "Reviewer": ["PM", "Data", "Content", "Reporting"],
        "Next step in the app": [
            "Approve excluded cases & sample counts",
            "Verify validation warnings & rerun if needed",
            "Decide retain/drop/revise for flagged items",
            "Download reporting pack + LO/grade insights"
        ],
        "Output used": [
            "Exclusion tracker + run summary",
            "Validation report + logs",
            "Unified item review table",
            "Final exports (Excel/CSV/PDF)"
        ]
    })
    st.dataframe(review_df, use_container_width=True, hide_index=True)

# 5. Impact
elif st.session_state.step == 5:
    callout("green", "Impact: faster cycles + higher confidence",
            "Time compression reduces coordination overhead and increases review quality through structured dashboards.")
    if show_notes:
        st.markdown("""
**What to say (11:00–12:30):**  
“This saves expert hours — not by cutting judgement, but by removing repetition.  
It improves quality by making review structured and auditable.”  
""")
    st.subheader("💰 Cost & time compression (interactive)")
    cost_calc()

# 6. Governance
elif st.session_state.step == 6:
    callout("blue", "Governance & CGI alignment",
            "R retained for IRT accuracy (TAM). Thresholds configurable. Run ID + audit logs. No automatic deletions without human approval.")
    if show_notes:
        st.markdown("""
**What to say (12:30–13:30):**  
“We retained R for IRT accuracy. Every run is reproducible.  
And nothing is excluded without a human approval step.”  
""")
    st.markdown("""
### Controls built in
- Version-locked R (TAM) environment  
- Configurable thresholds for flags  
- Run ID, file hashes, and logs  
- Approval checkpoints (PM/content)  
- Export pack standardized for consumers  
""")

# 7. Close
elif st.session_state.step == 7:
    callout("blue", "Close",
            "Previously, days were spent preparing data for judgement. Now, minutes are spent generating structured insights — so judgement can happen faster and more confidently.")
    if show_notes:
        st.markdown("""
**What to say (14:30–15:00):**  
“We didn’t automate expertise. We automated repetition.  
From script-based workflows to system-based intelligence.”  
""")
    st.subheader("🏁 Final message")
    st.markdown("""
## We automated repetition — not judgement.

**Days → Minutes** for technical processing  
**Humans remain in control** for CGI-specific decisions  
**One platform** for reliable, reproducible insight generation  
""")