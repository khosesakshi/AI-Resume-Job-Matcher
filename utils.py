
import re
import pymupdf


def extract_resume_text(uploaded_file):
    """Extract readable text from an uploaded PDF resume."""
    try:
        pdf_bytes = uploaded_file.getvalue()

        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as pdf:
            text = "\n".join(
                page.get_text() for page in pdf
            )

        if not text.strip():
            raise ValueError(
                "No text found. This PDF may be scanned."
            )

        return clean_text(text)

    except Exception as error:
        raise ValueError(
            f"Unable to read resume PDF: {error}"
        )


def clean_text(text):
    """Clean unnecessary spaces and blank lines."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
