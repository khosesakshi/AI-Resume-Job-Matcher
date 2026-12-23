
import os
import json
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    try:
        import streamlit as st
        API_KEY = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        API_KEY = None

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Configure it in .env or Streamlit Secrets."
    )

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(timeout=120000)
)


def generate_with_retry(prompt, max_attempts=3):

    for attempt in range(max_attempts):

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            return response

        except Exception as error:

            error_message = str(error).lower()

            temporary_errors = [
                "503",
                "unavailable",
                "429",
                "resource_exhausted",
                "500",
                "internal",
                "deadline"
            ]

            is_temporary = any(
                message in error_message
                for message in temporary_errors
            )

            if not is_temporary or attempt == max_attempts - 1:
                raise RuntimeError(
                    f"Gemini API failed after "
                    f"{attempt + 1} attempt(s): {error}"
                ) from error

            wait_time = 2 ** (attempt + 1)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

    raise RuntimeError("Gemini analysis failed.")


def analyze_resume(resume_text):

    prompt = f"""
    You are an expert professional resume analyst.

    Carefully analyse the COMPLETE resume provided below.

    Return ONLY valid JSON using this structure:

    {{
        "candidate_name": "",
        "professional_summary": "",
        "technical_skills": [],
        "soft_skills": [],
        "education": [],
        "experience": [],
        "projects": [],
        "certifications": [],
        "strengths": [],
        "weaknesses": [],
        "improvement_suggestions": [],
        "evidence_notes": []
    }}

    STRICT ACCURACY RULES:

    1. Extract information only from the actual resume.
    2. Never invent qualifications, CGPA, experience or skills.
    3. Preserve education details and scores exactly.
    4. Extract ALL projects mentioned in the resume.
    5. Keep every project as a separate object.
    6. For each project, extract project_name, description,
       technologies and key_features.
    7. Do not skip academic or personal projects.
    8. Never create additional projects.
    9. Do not treat academic projects as employment.
    10. Identify skills only when supported by resume content.
    11. Keep suggestions practical and specific.
    12. Never invent numerical achievements.
    13. If information is unavailable, use an empty string
        or empty list.
    14. Check the entire resume before completing analysis.

    RESUME TEXT:
    {resume_text}
    """

    response = generate_with_retry(prompt)

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    result = response.text.strip()

    if result.startswith("```"):
        lines = result.splitlines()

        if lines:
            lines = lines[1:]

        result = "\n".join(lines)

        if "```" in result:
            result = result.rsplit("```", 1)[0].strip()

    
    try:
        analysis = json.loads(result)

    except json.JSONDecodeError:
        import re

        # Remove trailing commas before } or ]
        cleaned_result = re.sub(
            r",\s*([}\]])",
            r"\1",
            result
        )

        try:
            analysis = json.loads(cleaned_result)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Gemini returned invalid JSON: {error}. "
                "Please try analysing again."
            )

    if not isinstance(analysis, dict):
        raise ValueError("Gemini response must be a JSON object.")

    return analysis



