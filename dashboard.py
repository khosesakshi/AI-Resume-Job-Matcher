
import streamlit as st
import plotly.express as px


def show_metric_card(title, value, subtitle, color):
    st.markdown(
        f"""
        <div class="dashboard-card metric-{color}">
            <div class="card-title">{title}</div>
            <div class="card-value">{value}</div>
            <div class="card-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_dashboard(analysis, match_result):

    st.markdown(
        '<h1 class="gradient-heading">🚀 AI Career Intelligence Dashboard</h1>',
        unsafe_allow_html=True
    )

    st.caption(
        "Your personalised resume and job compatibility overview"
    )

    # Get matching information safely
    match_score = match_result.get("match_percentage", 0)
    matched_skills = match_result.get("matched_skills", [])
    missing_skills = match_result.get("missing_skills", [])
    resume_skills = match_result.get("resume_skills", [])

    # Dashboard metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric_card(
            "Resume Match",
            f"{match_score}%",
            "Job compatibility",
            "purple"
        )

    with col2:
        show_metric_card(
            "Resume Skills",
            len(resume_skills),
            "Skills identified",
            "blue"
        )

    with col3:
        show_metric_card(
            "Matched Skills",
            len(matched_skills),
            "Skills matching job",
            "green"
        )

    with col4:
        show_metric_card(
            "Missing Skills",
            len(missing_skills),
            "Areas to improve",
            "orange"
        )

    st.divider()

    # Dashboard charts
    left, right = st.columns(2)

    with left:
        st.subheader("📊 Job Match Overview")

        chart_data = {
            "Category": ["Matched Skills", "Missing Skills"],
            "Count": [
                len(matched_skills),
                len(missing_skills)
            ]
        }

        fig = px.pie(
            chart_data,
            names="Category",
            values="Count",
            hole=0.65,
            title="Skill Compatibility"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E5E7EB"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("🎯 Match Score")

        st.metric(
            label="Overall Job Match",
            value=f"{match_score}%"
        )

        st.progress(
            max(0.0, min(float(match_score) / 100, 1.0))
        )

        if match_score >= 75:
            st.success("Strong initial skill match!")
        elif match_score >= 50:
            st.info("Good starting point. Some skills need improvement.")
        else:
            st.warning("Your resume needs more job-relevant skills.")

    st.divider()

    # Skills section
    st.subheader("🧠 Skills Intelligence")

    skill_col1, skill_col2 = st.columns(2)

    with skill_col1:
        st.markdown("#### ✅ Matched Skills")

        if matched_skills:
            for skill in matched_skills:
                st.markdown(f"- 🟢 {skill}")
        else:
            st.info("No matched skills identified yet.")

    with skill_col2:
        st.markdown("#### ⚠️ Missing Skills")

        if missing_skills:
            for skill in missing_skills:
                st.markdown(f"- 🔴 {skill}")
        else:
            st.success("No missing skills identified!")

    st.divider()

    # Candidate profile
    st.subheader("👤 Candidate Profile")

    st.markdown(
        f"**Name:** {analysis.get('candidate_name', 'Not available')}"
    )

    st.write(
        analysis.get(
            "professional_summary",
            "No professional summary available."
        )
    )
