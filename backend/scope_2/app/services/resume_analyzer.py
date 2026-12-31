
import re


SKILL_KEYWORDS = [
    "Python", "Java", "C++", "C", "JavaScript", "TypeScript",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis",
    "HTML", "CSS", "React", "Next.js", "Node.js", "Express",
    "FastAPI", "Flask", "Django", "REST API",
    "Machine Learning", "Deep Learning", "Artificial Intelligence",
    "Natural Language Processing", "NLP", "Computer Vision",
    "PyTorch", "TensorFlow", "Scikit-learn", "Pandas", "NumPy",
    "LangChain", "RAG", "LLM", "Generative AI",
    "FAISS", "Vector Database", "Docker", "Kubernetes",
    "Git", "GitHub", "Linux", "AWS", "Azure", "GCP",
    "Data Structures", "Algorithms", "OOP",
    "Power BI", "Tableau", "Excel"
]

EDUCATION_KEYWORDS = [
    "B.Tech", "B.E.", "Bachelor of Technology",
    "Bachelor of Engineering", "B.Sc", "BCA",
    "M.Tech", "M.E.", "Master of Technology",
    "MCA", "M.Sc", "MBA", "Ph.D",
    "Diploma", "Higher Secondary", "Senior Secondary"
]

EXPERIENCE_KEYWORDS = [
    "intern", "internship", "software engineer",
    "developer", "engineer", "work experience",
    "professional experience", "employment",
    "project", "freelance", "consultant"
]


DATE_PATTERN = re.compile(
    r"\b("
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
    r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{4}"
    r"|\d{1,2}[/-]\d{4}"
    r"|\d{4}"
    r")\s*[-–—]\s*("
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
    r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
    r"\s+\d{4}"
    r"|\d{1,2}[/-]\d{4}"
    r"|\d{4}"
    r"|Present|Current"
    r")\b",
    re.IGNORECASE
)


def _contains_keyword(text: str, keyword: str) -> bool:
    """
    Check whether a keyword appears as a separate term.
    """

    pattern = (
        r"(?<![a-zA-Z0-9])"
        + re.escape(keyword)
        + r"(?![a-zA-Z0-9])"
    )

    return bool(
        re.search(pattern, text, re.IGNORECASE)
    )


def extract_skills(resume_text: str) -> list:
    """
    Identify skills using a predefined keyword list.
    """

    skills = []

    for skill in SKILL_KEYWORDS:
        if _contains_keyword(resume_text, skill):
            skills.append(skill)

    return skills


def extract_education(resume_text: str) -> list:
    """
    Extract qualification and date range separately.
    """

    education_entries = []

    for line in resume_text.splitlines():
        line = line.strip()

        if not line:
            continue

        has_education_keyword = any(
            _contains_keyword(line, keyword)
            for keyword in EDUCATION_KEYWORDS
        )

        if not has_education_keyword:
            continue

        date_match = DATE_PATTERN.search(line)

        if date_match:
            dates = date_match.group(0).strip()

            qualification = (
                line[:date_match.start()]
                + line[date_match.end():]
            )

            qualification = re.sub(
                r"[\t|,;–—-]+$",
                "",
                qualification
            ).strip()

            qualification = re.sub(
                r"^[\t|,;–—-]+",
                "",
                qualification
            ).strip()

        else:
            qualification = line
            dates = None

        education_entries.append({
            "qualification": qualification,
            "dates": dates
        })

    return education_entries


def extract_experience(resume_text: str) -> list:
    """
    Identify experience and project-related lines.
    """

    experience_lines = []

    for line in resume_text.splitlines():
        line = line.strip()

        if not line:
            continue

        if any(
            _contains_keyword(line, keyword)
            for keyword in EXPERIENCE_KEYWORDS
        ):
            experience_lines.append(line)

    return experience_lines


def extract_experience_years(resume_text: str):
    """
    Extract explicitly mentioned years of experience.

    Returns None when the resume does not state a duration.
    """

    pattern = (
        r"(\d+(?:\.\d+)?)\s*\+?\s*"
        r"(?:years?|yrs?)\s+(?:of\s+)?experience"
    )

    matches = re.findall(
        pattern,
        resume_text,
        re.IGNORECASE
    )

    if not matches:
        return None

    return max(
        float(value)
        for value in matches
    )


def analyze_resume(resume_text: str) -> dict:
    """
    Generate a structured analysis of resume text.
    """

    if not resume_text or not resume_text.strip():
        raise ValueError(
            "Resume text cannot be empty."
        )

    skills = extract_skills(resume_text)
    education = extract_education(resume_text)
    experience = extract_experience(resume_text)
    experience_years = extract_experience_years(resume_text)

    return {
        "skills": skills,
        "education": education,
        "experience": experience,
        "experience_years": experience_years,
        "total_skills_found": len(skills)
    }
