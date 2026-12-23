
import re


SKILL_LIBRARY = [
    "python", "java", "c++", "c", "javascript",
    "html", "css", "react", "node.js", "flask",
    "django", "streamlit", "sql", "mongodb",
    "mysql", "postgresql", "machine learning",
    "deep learning", "artificial intelligence",
    "data science", "data analysis", "nlp",
    "computer vision", "tensorflow", "pytorch",
    "pandas", "numpy", "scikit-learn",
    "power bi", "excel", "git", "github",
    "rest api", "aws", "azure", "docker",
    "communication", "problem solving",
    "teamwork", "leadership"
]


def find_skills(text):
    """Find recognised skills in a text."""
    text = text.lower()
    found = []

    for skill in SKILL_LIBRARY:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            found.append(skill)

    return found


def calculate_match(resume_analysis, job_description):
    """Compare resume skills with job requirements."""

    resume_skills = set(
        skill.lower()
        for skill in resume_analysis.get("technical_skills", [])
        + resume_analysis.get("soft_skills", [])
    )

    job_skills = set(find_skills(job_description))

    matched_skills = sorted(resume_skills & job_skills)
    missing_skills = sorted(job_skills - resume_skills)

    if job_skills:
        match_percentage = round(
            len(matched_skills) / len(job_skills) * 100,
            2
        )
    else:
        match_percentage = 0

    return {
        "match_percentage": match_percentage,
        "resume_skills": sorted(resume_skills),
        "required_skills": sorted(job_skills),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "total_required_skills": len(job_skills)
    }
