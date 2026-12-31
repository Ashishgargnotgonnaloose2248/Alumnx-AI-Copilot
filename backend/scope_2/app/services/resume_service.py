
from scope_2.app.services.resume_parser import extract_resume_text
from scope_2.app.services.resume_analyzer import analyze_resume


def process_resume(file_bytes: bytes, filename: str) -> dict:
    """
    Extract and analyze an uploaded resume.
    """

    resume_text = extract_resume_text(
        file_bytes=file_bytes,
        filename=filename
    )

    analysis = analyze_resume(resume_text)

    return {
        "filename": filename,
        "resume_text": resume_text,
        "analysis": analysis
    }
