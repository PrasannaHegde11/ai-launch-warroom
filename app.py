import streamlit as st
import time
import plotly.graph_objects as go
from utils.personas import grill_persona, PERSONAS
from utils.scoring import calculate_scores
from utils.memo import generate_memo

# --- APP CONFIGURATION ---
st.set_page_config(
    page_title="AI Launch Readiness Room", 
    page_icon="🚀", 
    layout="wide"
)

# --- INJECT CUSTOM CSS ---
st.markdown("""
    <style>
    /* ── Persona Cards ── */
    .persona-card {
        border-radius: 12px;
        margin-bottom: 12px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .persona-header {
        padding: 10px 14px;
        font-weight: 700;
        font-size: 0.95rem;
        letter-spacing: 0.03em;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .persona-body {
        background-color: #1a1d27;
        padding: 14px 16px;
        font-size: 0.88rem;
        line-height: 1.65;
        color: #dde2f0;
    }

    /* ── Metric Cards ── */
    .metric-card {
        padding: 18px 15px;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 8px;
        border: 1px solid rgba(255,255,255,0.07);
    }
    .metric-card .score {
        font-size: 2.2rem;
        font-weight: 800;
        line-height: 1.1;
    }
    .metric-card .label {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        opacity: 0.8;
        margin-bottom: 6px;
    }
    .metric-card .description {
        font-size: 0.76rem;
        color: #a0aec0;
        margin-top: 6px;
        line-height: 1.5;
    }
    .metric-card .tier-badge {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 2px 10px;
        border-radius: 20px;
        margin-top: 6px;
    }
    .metric-card .recommendation {
        font-size: 0.76rem;
        margin-top: 10px;
        padding: 7px 10px;
        border-radius: 8px;
        text-align: left;
        line-height: 1.5;
    }

    /* Metric accent themes (unique per metric) */
    .m-trust      { background-color: #0d1f2d; border-top: 4px solid #06b6d4; }
    .m-compliance { background-color: #1a1228; border-top: 4px solid #a855f7; }
    .m-moat       { background-color: #1f1508; border-top: 4px solid #f97316; }
    .m-viability  { background-color: #0d2018; border-top: 4px solid #10b981; }

    .score-trust      { color: #06b6d4; }
    .score-compliance { color: #a855f7; }
    .score-moat       { color: #f97316; }
    .score-viability  { color: #10b981; }

    /* Tier badges */
    .badge-good    { background-color: #052e16; color: #4ade80; }
    .badge-mid     { background-color: #2d1a00; color: #fbbf24; }
    .badge-bad     { background-color: #2d0a0a; color: #f87171; }

    /* Recommendation blocks */
    .rec-good { background-color: #052e16; color: #86efac; }
    .rec-mid  { background-color: #2d1a00; color: #fde68a; }
    .rec-bad  { background-color: #2d0a0a; color: #fca5a5; }
    </style>
    """, unsafe_allow_html=True)

# --- PERSONA ACCENT COLORS (for War Room section) ---
PERSONA_STYLES = {
    "skeptical_user":    {"bg": "#2d1657", "color": "#d8b4fe", "border": "#a855f7"},
    "gdpr_regulator":    {"bg": "#0f2d5a", "color": "#93c5fd", "border": "#3b82f6"},
    "competitor_analyst":{"bg": "#3b1a08", "color": "#fed7aa", "border": "#f97316"},
    "investor":          {"bg": "#2d2000", "color": "#fde68a", "border": "#eab308"},
}

def render_persona_card(persona_key, persona, feedback):
    style = PERSONA_STYLES.get(persona_key, {"bg": "#1e1e2e", "color": "#e2e8f0", "border": "#6b7280"})
    st.markdown(f"""
    <div class="persona-card" style="border-top: 3px solid {style['border']};">
        <div class="persona-header" style="background-color:{style['bg']}; color:{style['color']};">
            {persona['emoji']} {persona['name']}
        </div>
        <div class="persona-body">{feedback}</div>
    </div>
    """, unsafe_allow_html=True)

# --- HELPER: Render an enhanced metric card ---
METRIC_META = {
    "trust": {
        "label": "User Trust",
        "emoji": "🤝",
        "card_class": "m-trust",
        "score_class": "score-trust",
        "description": "How much end-users will trust and willingly adopt this product.",
        "recommendations": {
            "good": "✅ Strong foundation — consider publishing a public trust & safety page.",
            "mid":  "⚠️ Run user testing sessions to identify friction points around trust.",
            "bad":  "🛑 Invest urgently in explainability features and a transparent privacy policy.",
        }
    },
    "compliance": {
        "label": "Compliance",
        "emoji": "⚖️",
        "card_class": "m-compliance",
        "score_class": "score-compliance",
        "description": "Regulatory and legal risk exposure (GDPR, data residency, automated decisions).",
        "recommendations": {
            "good": "✅ Healthy posture — maintain it with periodic compliance audits.",
            "mid":  "⚠️ Conduct a GDPR / data residency audit before shipping.",
            "bad":  "🛑 Consult a data privacy lawyer immediately — do not launch.",
        }
    },
    "moat": {
        "label": "Competitive Moat",
        "emoji": "🏰",
        "card_class": "m-moat",
        "score_class": "score-moat",
        "description": "How defensible and unique the product is against competitors.",
        "recommendations": {
            "good": "✅ Strong moat — explore patents or exclusive data partnerships.",
            "mid":  "⚠️ Accelerate proprietary data collection or deepen integrations.",
            "bad":  "🛑 Identify a unique data asset or workflow lock-in before launch.",
        }
    },
    "viability": {
        "label": "Viability",
        "emoji": "💰",
        "card_class": "m-viability",
        "score_class": "score-viability",
        "description": "Strength and sustainability of the business model and unit economics.",
        "recommendations": {
            "good": "✅ Solid model — focus on reducing CAC and improving LTV.",
            "mid":  "⚠️ Validate willingness to pay with a paid pilot program.",
            "bad":  "🛑 Revisit pricing model and unit economics before scaling.",
        }
    },
}

def render_metric_card(metric_key, score):
    meta = METRIC_META[metric_key]
    if score >= 7:
        tier_label, tier_class, rec_class = "🟢 Good", "badge-good", "rec-good"
        rec_key = "good"
    elif score >= 5:
        tier_label, tier_class, rec_class = "🟡 Needs Work", "badge-mid", "rec-mid"
        rec_key = "mid"
    else:
        tier_label, tier_class, rec_class = "🔴 Critical", "badge-bad", "rec-bad"
        rec_key = "bad"

    recommendation = meta["recommendations"][rec_key]

    st.markdown(f"""
    <div class="metric-card {meta['card_class']}">
        <div class="label">{meta['emoji']} {meta['label']}</div>
        <div class="score {meta['score_class']}">{score}<span style="font-size:1rem;opacity:0.5;color:#94a3b8">/10</span></div>
        <span class="tier-badge {tier_class}">{tier_label}</span>
        <div class="description">{meta['description']}</div>
        <div class="recommendation {rec_class}">{recommendation}</div>
    </div>
    """, unsafe_allow_html=True)

st.title("🚀 AI Product Launch Readiness Room")
st.markdown("*Run your AI strategy through a war room of stakeholders before you ship.*")

# --- SIDEBAR: PRODUCT DEFINITION ---
with st.sidebar:
    st.header("Product Definition")
    st.info("Define your AI product to start the simulation.")
    
    with st.form("product_form"):
        name = st.text_input("Product Name", value="HireIQ")
        market = st.text_input("Industry/Market", value="HR Tech")
        target_users = st.text_input("Target Users", value="Recruiters & HR Managers")
        ai_cap = st.text_input("Core AI Tech", value="LLM-based Resume Ranking")
        desc = st.text_area(
            "Product Description", 
            value="An AI tool that ranks candidates based on skill-gap analysis and flags potential bias in shortlists.",
            height=150
        )
        submitted = st.form_submit_button("🔥 Enter the War Room", width='stretch')

    st.divider()
    st.header("🛠️ Developer Settings")
    mock_mode = st.toggle("Enable Mock Data Mode", value=True)

# --- MAIN EXECUTION ---
if submitted:
    product_idea = {
        "name": name, "description": desc, "market": market,
        "target_users": target_users, "ai_capability": ai_cap
    }
    
    # Visual Progress Bar
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    st.subheader(f"🎙️ War Room Session: {name}")
    st.divider()

    # 1. PERSONA REVIEW SECTION
    results_text = ""
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)
    display_cols = [col1, col2, col3, col4]
    
    persona_keys = list(PERSONAS.keys())
    
    for i, persona_key in enumerate(persona_keys):
        persona = PERSONAS[persona_key]
        status_text.text(f"Summoning {persona['name']}...")
        progress_bar.progress((i + 1) * 20)

        with display_cols[i]:
            if mock_mode:
                time.sleep(0.5)
                feedback = f"{persona['name']} Analysis: While {ai_cap} is a strong start, the value prop for {target_users} needs clearer quantification."
            else:
                time.sleep(2)
                feedback = grill_persona(persona_key, product_idea)

            render_persona_card(persona_key, persona, feedback)
            results_text += f"STAKEHOLDER {persona['name']}: {feedback}\n\n"

    # 2. DASHBOARD SECTION
    progress_bar.progress(90)
    status_text.text("Synthesizing Final Readiness Score...")
    st.divider()
    st.header("📊 Launch Readiness Dashboard")
    
    if mock_mode:
        scores = {"trust": 8, "compliance": 7, "moat": 6, "viability": 9, "reasoning": "Strong PM fit."}
    else:
        time.sleep(5)
        scores = calculate_scores(product_idea, results_text)
    
    progress_bar.progress(100)
    status_text.empty()

    # Enhanced Metric Cards Row
    m1, m2, m3, m4 = st.columns(4)
    with m1: render_metric_card("trust", scores['trust'])
    with m2: render_metric_card("compliance", scores['compliance'])
    with m3: render_metric_card("moat", scores['moat'])
    with m4: render_metric_card("viability", scores['viability'])

    # Layout for Verdict and Radar
    dash_col1, dash_col2 = st.columns([1, 2])
    with dash_col1:
        avg_score = (scores['trust'] + scores['compliance'] + scores['moat'] + scores['viability']) / 4 * 10
        st.write(f"### Overall Readiness: {avg_score}%")
        
        if avg_score > 75:
            st.success("✅ **VERDICT: SHIP IT**")
        elif avg_score > 50:
            st.warning("⚠️ **VERDICT: ITERATE**")
        else:
            st.error("🛑 **VERDICT: HALT & PIVOT**")
        
        st.info(f"**Strategy Note:** {scores['reasoning']}")

    with dash_col2:
        categories = ['User Trust', 'Compliance', 'Moat', 'Viability']
        values     = [scores['trust'], scores['compliance'], scores['moat'], scores['viability']]
        colors     = ['#06b6d4', '#a855f7', '#f97316', '#10b981']

        fig = go.Figure()
        # Filled area
        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],
            theta=categories + [categories[0]],
            fill='toself',
            fillcolor='rgba(99,102,241,0.15)',
            line=dict(color='#6366f1', width=2),
            name='Score',
            hovertemplate='%{theta}: %{r}/10<extra></extra>'
        ))
        # Individual colored markers per axis
        for cat, val, col in zip(categories, values, colors):
            fig.add_trace(go.Scatterpolar(
                r=[val], theta=[cat],
                mode='markers',
                marker=dict(color=col, size=10),
                name=cat,
                hovertemplate=f'{cat}: {val}/10<extra></extra>'
            ))
        fig.update_layout(
            polar=dict(
                bgcolor='#0f1117',
                radialaxis=dict(visible=True, range=[0, 10], color='#4a5568', gridcolor='#2d3748'),
                angularaxis=dict(color='#a0aec0')
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True,
            legend=dict(font=dict(color='#a0aec0'), bgcolor='rgba(0,0,0,0)'),
            margin=dict(t=20, b=20)
        )
        st.plotly_chart(fig, use_container_width=True)

    # 3. STRATEGY MEMO SECTION
    st.divider()
    st.header("📝 Executive Strategy Memo")
    if st.button("Generate Strategy Memo", width='stretch'):
        with st.spinner("CPO is drafting the memo..."):
            memo_content = generate_memo(product_idea, results_text, scores) if not mock_mode else "Demo Memo: Focus on scalability."
            st.markdown(memo_content)
            st.download_button("📥 Download Strategy Memo", data=memo_content, file_name=f"{name}_Memo.txt")

else:
    st.info("👈 Fill out the product details in the sidebar to begin the simulation.")