

import re
import socket
import hashlib
import streamlit as st
import fitz

# Prefer IPv4 for Gemini connection
original_getaddrinfo = socket.getaddrinfo


def ipv4_first(host, port, *args, **kwargs):
    results = original_getaddrinfo(host, port, *args, **kwargs)
    ipv4 = [
        result for result in results
        if result[0] == socket.AF_INET
    ]
    return ipv4 or results


socket.getaddrinfo = ipv4_first

from styles import apply_dark_theme
from dashboard import show_dashboard
from utils import extract_resume_text
from analyzer import analyze_resume
from matcher import calculate_match
from report_generator import generate_pdf_report


# --------------------------------------------------
# CONTACT EXTRACTION
# --------------------------------------------------

def extract_contact_details(resume_text, pdf_bytes=None):

    details = {
        "email": "",
        "phone": "",
        "linkedin": "",
        "github": "",
        "instagram": ""
    }

    # Extract email
    email_match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        resume_text
    )

    if email_match:
        details["email"] = email_match.group(0)

    # Extract phone number
    phone_matches = re.findall(
        r"(?:\+?\d{1,3}[\s.-]?)?(?:\d[\s.-]?){10,12}",
        resume_text
    )

    for phone in phone_matches:
        digits = re.sub(r"\D", "", phone)

        if len(digits) >= 10:
            details["phone"] = phone.strip()
            break

    # Extract social profile URLs from resume text
    patterns = {
        "linkedin": r"(?:https?://)?(?:www\.)?linkedin\.com/in/[^\s,;<>]+",
        "github": r"(?:https?://)?(?:www\.)?github\.com/[^\s,;<>]+",
        "instagram": r"(?:https?://)?(?:www\.)?instagram\.com/[^\s,;<>]+"
    }

    for platform, pattern in patterns.items():

        match = re.search(pattern, resume_text, re.IGNORECASE)

        if match:
            url = match.group(0).rstrip(".,;)")
            if not url.startswith("http"):
                url = "https://" + url

            details[platform] = url

    # Extract clickable PDF hyperlink annotations
    if pdf_bytes:

        try:
            pdf_document = fitz.open(
                stream=pdf_bytes,
                filetype="pdf"
            )

            for page in pdf_document:

                for link in page.get_links():

                    uri = link.get("uri", "")

                    if not uri:
                        continue

                    uri_lower = uri.lower()

                    if "linkedin.com" in uri_lower:
                        details["linkedin"] = uri

                    elif "github.com" in uri_lower:
                        details["github"] = uri

                    elif "instagram.com" in uri_lower:
                        details["instagram"] = uri

                    elif uri_lower.startswith("mailto:"):
                        details["email"] = uri.replace(
                            "mailto:", ""
                        )

                    elif uri_lower.startswith("tel:"):
                        details["phone"] = uri.replace(
                            "tel:", ""
                        )

            pdf_document.close()

        except Exception:
            pass

    return details


def clean_profile_url(url, platform):

    url = url.strip()

    if not url:
        return ""

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    allowed_domains = {
        "linkedin": "linkedin.com",
        "github": "github.com",
        "instagram": "instagram.com"
    }

    from urllib.parse import urlparse

    parsed = urlparse(url)
    domain = parsed.netloc.lower().replace("www.", "")

    if domain == allowed_domains[platform]:
        return url

    return ""


def create_instagram_url(username):

    username = username.strip().lstrip("@")

    if not username:
        return ""

    # Allow only valid Instagram username characters
    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):
        return ""

    return f"https://www.instagram.com/{username}/"


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SK AI Resume Analyzer & Job Matcher",
    page_icon="🤖",
    layout="wide"
)

st.header("SK AI Resume Analyzer & Job Matcher")

st.text("""
Free AI-powered resume analyzer and job matching tool.
Upload your resume, compare it with job descriptions,
identify skill gaps and receive personalized career suggestions.
""")

apply_dark_theme()


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

default_values = {
    "analysis": None,
    "match_result": None,
    "resume_text": "",
    "resume_signature": None,
    "email_input": "",
    "phone_input": "",
    "linkedin_input": "",
    "github_input": "",
    "instagram_input": ""
}

for key, value in default_values.items():

    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.main-title {
    font-size: 35px;
    font-weight: 800;
    color: #F9FAFB;
}

.subtitle {
    color: #9CA3AF;
    font-size: 16px;
}

.section-title {
    font-size: 24px;
    font-weight: 700;
}

.dashboard-card {
    min-height: 125px;
    transition: 0.3s ease;
}

.dashboard-card:hover {
    border-color: #818CF8;
    transform: translateY(-3px);
}

.stDownloadButton button {
    background: linear-gradient(90deg, #6366F1, #8B5CF6);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🤖 AI Resume & Job Matching Agent</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Analyse your resume, discover skill gaps and improve your job application using AI.</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("🚀 AI Resume Matcher")

st.sidebar.write(
    "Your intelligent career assistant."
)

st.sidebar.markdown("---")

st.sidebar.markdown("### ✨ Quick Navigation")

st.sidebar.markdown("""
<a href="#resume-upload">📄 Resume Upload</a><br><br>
<a href="#job-description">🎯 Job Description</a><br><br>
<a href="#contact-details">👤 Contact & Social Profiles</a><br><br>
<a href="#advanced-dashboard">📊 Dashboard</a><br><br>
<a href="#resume-improvement">💡 Resume Improvement</a><br><br>
<a href="#education">🎓 Education</a><br><br>
<a href="#project-portfolio">🚀 Projects</a><br><br>
<a href="#experience-certifications">💼 Experience</a><br><br>
<a href="#pdf-report">📥 PDF Report</a>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

st.sidebar.info(
    "Upload your resume and job description "
    "to get your personalised career insights."
)


# --------------------------------------------------
# 1. RESUME UPLOAD
# --------------------------------------------------

st.markdown(
    '<div id="resume-upload"></div>',
    unsafe_allow_html=True
)

st.header("📄 1. Upload Your Resume")

uploaded_file = st.file_uploader(
    "Upload your resume (PDF)",
    type=["pdf"],
    help="Upload your latest resume in PDF format."
)

if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()

    current_signature = hashlib.md5(
        pdf_bytes
    ).hexdigest()

    if current_signature != st.session_state.resume_signature:

        with st.spinner("Extracting resume information..."):

            uploaded_file.seek(0)

            resume_text = extract_resume_text(
                uploaded_file
            )

            st.session_state.resume_text = resume_text
            st.session_state.resume_signature = current_signature

            extracted = extract_contact_details(
                resume_text,
                pdf_bytes
            )

            # Populate fields before creating their widgets
            st.session_state.email_input = extracted["email"]
            st.session_state.phone_input = extracted["phone"]
            st.session_state.linkedin_input = extracted["linkedin"]
            st.session_state.github_input = extracted["github"]

            # Convert an extracted Instagram URL to username
            instagram_url = extracted["instagram"]

            if instagram_url:
                username = instagram_url.rstrip("/").split("/")[-1]
                st.session_state.instagram_input = username

            # Clear old analysis for a newly uploaded resume
            st.session_state.analysis = None
            st.session_state.match_result = None

        if resume_text.strip():
            st.success("Resume uploaded and information extracted!")
        else:
            st.warning(
                "No readable text was found. "
                "This may be a scanned PDF."
            )

    st.caption(f"Uploaded file: {uploaded_file.name}")

else:

    if st.session_state.resume_signature is not None:

        st.session_state.resume_signature = None
        st.session_state.resume_text = ""
        st.session_state.analysis = None
        st.session_state.match_result = None

        st.session_state.email_input = ""
        st.session_state.phone_input = ""
        st.session_state.linkedin_input = ""
        st.session_state.github_input = ""
        st.session_state.instagram_input = ""

    st.info("Please upload your resume PDF.")


st.divider()


# --------------------------------------------------
# 2. JOB DESCRIPTION
# --------------------------------------------------

st.markdown(
    '<div id="job-description"></div>',
    unsafe_allow_html=True
)

st.header("🎯 2. Job Description")

job_description = st.text_area(
    "Paste the job description",
    height=220,
    placeholder="Paste the complete job description here..."
)

st.divider()


# --------------------------------------------------
# 3. CONTACT DETAILS AND SOCIAL PROFILES
# --------------------------------------------------

st.markdown(
    '<div id="contact-details"></div>',
    unsafe_allow_html=True
)

st.header("👤 3. Contact Details & Social Profiles")

st.caption(
    "Your details are extracted from your resume wherever possible. "
    "You can also edit or enter them manually."
)

col1, col2 = st.columns(2)

with col1:

    email = st.text_input(
        "📧 Email Address",
        key="email_input",
        placeholder="your.email@example.com"
    )

    phone = st.text_input(
        "📱 Mobile Number",
        key="phone_input",
        placeholder="Enter your mobile number"
    )

    linkedin = st.text_input(
        "💼 LinkedIn Profile URL",
        key="linkedin_input",
        placeholder="https://www.linkedin.com/in/your-profile/"
    )

with col2:

    github = st.text_input(
        "💻 GitHub Profile URL",
        key="github_input",
        placeholder="https://github.com/your-username"
    )

    instagram_username = st.text_input(
        "📸 Instagram Username",
        key="instagram_input",
        placeholder="Enter your Instagram ID (without @)"
    )

    st.caption(
        "Example: sakshi_123 — do not enter @ or the full URL."
    )


# Create clickable profile links
linkedin_url = clean_profile_url(
    linkedin,
    "linkedin"
)

github_url = clean_profile_url(
    github,
    "github"
)

instagram_url = create_instagram_url(
    instagram_username
)

st.markdown("### 🔗 Profile Link Preview")

link_col1, link_col2, link_col3 = st.columns(3)

with link_col1:

    if linkedin_url:
        st.link_button(
            "Open LinkedIn ↗",
            linkedin_url,
            use_container_width=True
        )
    elif linkedin.strip():
        st.warning("Please enter a valid LinkedIn URL.")

with link_col2:

    if github_url:
        st.link_button(
            "Open GitHub ↗",
            github_url,
            use_container_width=True
        )
    elif github.strip():
        st.warning("Please enter a valid GitHub URL.")

with link_col3:

    if instagram_url:
        st.link_button(
            "Open Instagram ↗",
            instagram_url,
            use_container_width=True
        )
    elif instagram_username.strip():
        st.warning("Please enter a valid Instagram username.")


st.divider()


# --------------------------------------------------
# 4. ANALYSE RESUME
# --------------------------------------------------

st.header("🚀 4. Analyse Your Resume")

if st.button(
    "🚀 Analyse My Resume",
    type="primary",
    use_container_width=True
):

    if uploaded_file is None:

        st.warning("Please upload your resume PDF.")

    elif not st.session_state.resume_text.strip():

        st.warning(
            "No readable resume text was found. "
            "Please upload a text-based PDF."
        )

    elif not job_description.strip():

        st.warning("Please enter a job description.")

    else:

        try:

            # Resume analysis
            with st.spinner(
                "🤖 Gemini AI is analysing your resume..."
            ):

                analysis = analyze_resume(
                    st.session_state.resume_text
                )

            # Job matching
            with st.spinner(
                "📊 Calculating job matching score..."
            ):

                match_result = calculate_match(
                    analysis,
                    job_description
                )

            st.session_state.analysis = analysis
            st.session_state.match_result = match_result

            st.success(
                "Your resume analysis is completed successfully!"
            )

        except Exception as error:

            st.error(f"Analysis failed: {error}")

            st.info(
                "Please check your internet connection, "
                "Gemini API availability and resume PDF."
            )


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

analysis = st.session_state.analysis
match_result = st.session_state.match_result


if analysis and match_result:

    st.divider()

    # --------------------------------------------------
    # ADVANCED DASHBOARD
    # --------------------------------------------------

    st.markdown(
        '<div id="advanced-dashboard"></div>',
        unsafe_allow_html=True
    )

    st.header("📊 5. Advanced Dashboard")

    show_dashboard(
        analysis,
        match_result
    )

    st.divider()

    # --------------------------------------------------
    # CLICKABLE CONTACT DETAILS
    # --------------------------------------------------

    st.header("👤 Candidate Contact Profile")

    contact_col1, contact_col2 = st.columns(2)

    with contact_col1:

        st.markdown("**Email**")

        if email.strip():
            st.link_button(
                f"📧 {email}",
                f"mailto:{email}",
                use_container_width=True
            )
        else:
            st.caption("Email not provided.")

        st.markdown("**Mobile Number**")

        if phone.strip():

            clean_phone = re.sub(
                r"[^\d+]",
                "",
                phone
            )

            st.link_button(
                f"📱 {phone}",
                f"tel:{clean_phone}",
                use_container_width=True
            )
        else:
            st.caption("Mobile number not provided.")

    with contact_col2:

        st.markdown("**Social Profiles**")

        if linkedin_url:
            st.link_button(
                "💼 LinkedIn Profile",
                linkedin_url,
                use_container_width=True
            )

        if github_url:
            st.link_button(
                "💻 GitHub Profile",
                github_url,
                use_container_width=True
            )

        if instagram_url:
            st.link_button(
                "📸 Instagram Profile",
                instagram_url,
                use_container_width=True
            )

    st.divider()

    # --------------------------------------------------
    # RESUME IMPROVEMENT
    # --------------------------------------------------

    st.markdown(
        '<div id="resume-improvement"></div>',
        unsafe_allow_html=True
    )

    st.header("💡 6. Resume Improvement")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("💪 Strengths")

        strengths = analysis.get(
            "strengths", []
        )

        if strengths:

            for item in strengths:
                st.write(f"✅ {item}")

        else:
            st.info("No strengths identified.")

        st.subheader("⚠️ Weaknesses")

        weaknesses = analysis.get(
            "weaknesses", []
        )

        if weaknesses:

            for item in weaknesses:
                st.write(f"⚠️ {item}")

        else:
            st.info("No weaknesses identified.")

    with col2:

        st.subheader("💡 Improvement Suggestions")

        suggestions = analysis.get(
            "improvement_suggestions", []
        )

        if suggestions:

            for item in suggestions:
                st.write(f"💡 {item}")

        else:
            st.info("No suggestions available.")

    st.divider()

    # --------------------------------------------------
    # EDUCATION
    # --------------------------------------------------

    st.markdown(
        '<div id="education"></div>',
        unsafe_allow_html=True
    )

    st.header("🎓 7. Education")

    education = analysis.get(
        "education", []
    )

    if education:

        for index, edu in enumerate(
            education,
            start=1
        ):

            if isinstance(edu, dict):

                degree = edu.get(
                    "degree", "Not specified"
                )

                institution = edu.get(
                    "institution", "Not specified"
                )

                duration = edu.get(
                    "duration", ""
                )

                score = edu.get(
                    "score", ""
                )

                with st.container(border=True):

                    st.markdown(
                        f"**{index}. {degree}**"
                    )

                    st.write(f"🏫 {institution}")

                    if duration:
                        st.write(f"📅 {duration}")

                    if score:
                        st.write(f"🏆 {score}")

            else:

                st.write(
                    f"**{index}. {edu}**"
                )

    else:

        st.info(
            "No education details found in the resume."
        )

    st.divider()

    # --------------------------------------------------
    # PROJECT PORTFOLIO
    # --------------------------------------------------

    st.markdown(
        '<div id="project-portfolio"></div>',
        unsafe_allow_html=True
    )

    st.header("🚀 8. Project Portfolio")

    projects = analysis.get(
        "projects", []
    )

    with st.expander(
        f"View All Projects ({len(projects)})",
        expanded=True
    ):

        if projects:

            for index, project in enumerate(
                projects,
                start=1
            ):

                if isinstance(project, dict):

                    project_name = project.get(
                        "project_name",
                        f"Project {index}"
                    )

                    with st.container(border=True):

                        st.markdown(
                            f"### 🚀 {project_name}"
                        )

                        description = project.get(
                            "description", ""
                        )

                        if description:
                            st.write(description)

                        technologies = project.get(
                            "technologies", []
                        )

                        st.write("**Technologies:**")

                        if isinstance(technologies, list):

                            if technologies:
                                st.write(
                                    ", ".join(
                                        str(tech)
                                        for tech in technologies
                                    )
                                )
                            else:
                                st.write("Not specified")

                        elif technologies:
                            st.write(technologies)

                        else:
                            st.write("Not specified")

                        features = project.get(
                            "key_features", []
                        )

                        if isinstance(features, str):
                            features = [features]

                        st.write("**Key Features:**")

                        if features:

                            for feature in features:
                                st.write(f"• {feature}")

                        else:
                            st.write("Not specified")

                else:

                    st.write(
                        f"**Project {index}:** {project}"
                    )

        else:

            st.info(
                "No projects were identified in the resume."
            )

    st.divider()

    # --------------------------------------------------
    # EXPERIENCE AND CERTIFICATIONS
    # --------------------------------------------------

    st.markdown(
        '<div id="experience-certifications"></div>',
        unsafe_allow_html=True
    )

    st.header("💼 9. Experience & Certifications")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Experience")

        experience = analysis.get(
            "experience", []
        )

        if experience:

            for item in experience:

                if isinstance(item, dict):

                    st.write(
                        f"• {item.get('role', item)}"
                    )

                else:

                    st.write(f"• {item}")

        else:

            st.info("No experience listed.")

    with col2:

        st.subheader("Certifications")

        certifications = analysis.get(
            "certifications", []
        )

        if certifications:

            for item in certifications:
                st.write(f"• {item}")

        else:

            st.info("No certifications listed.")

    st.divider()

    # --------------------------------------------------
    # PDF REPORT
    # --------------------------------------------------

    st.markdown(
        '<div id="pdf-report"></div>',
        unsafe_allow_html=True
    )

    st.header("📥 10. Download Your Report")

    pdf_data = generate_pdf_report(
        analysis,
        match_result
    )

    st.download_button(
        label="📄 Download Resume Analysis PDF",
        data=pdf_data,
        file_name="Resume_Analysis_Report.pdf",
        mime="application/pdf",
        use_container_width=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

# --------------------------------------------------
# DEVELOPER FOOTER
# --------------------------------------------------

st.divider()

with st.container(border=True):

    st.markdown(
        "<h3>🤖 AI Resume & Job Matching Agent</h3>",
        unsafe_allow_html=True
    )

    st.caption("Designed & Developed by")

    st.markdown("## Sakshi Khose")

    col1, col2 = st.columns(2)

    with col1:
        st.link_button(
            "📧 Email",
            "mailto:sakshikhose18@gmail.com",
            width="stretch"
        )

    with col2:
        st.link_button(
            "💼 LinkedIn",
            "https://www.linkedin.com/in/sakshi-khose-542104375/",
            width="stretch"
        )

    st.divider()

    st.caption(
        "Powered by Python, Streamlit & Google Gemini"
    )

    st.caption(
        "© 2026 Sakshi Khose. All rights reserved."
    )
