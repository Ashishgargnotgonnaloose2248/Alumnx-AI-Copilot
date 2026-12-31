
import re


SKILL_ALIASES = {
    # Large Language Models
    "llms": "llm",
    "large language model": "llm",
    "large language models": "llm",

    # Retrieval Augmented Generation
    "rag": "rag",
    "retrieval augmented generation": "rag",

    # Vector databases
    "vector databases": "vector database",
    "vector database": "vector database",

    # REST APIs
    "rest apis": "rest api",
    "rest api": "rest api",

    # Generative AI
    "generative ai": "generative ai",

    # Machine Learning
    "machine learning": "machine learning",

    # Programming languages
    "js": "javascript",
    "javascript": "javascript",
    "ts": "typescript",
    "typescript": "typescript",

    # Frameworks
    "fast api": "fastapi",
    "fastapi": "fastapi",
    "lang chain": "langchain",
    "langchain": "langchain",
    "lang graph": "langgraph",
    "langgraph": "langgraph",

    # Data libraries
    "scikit learn": "scikit-learn",
    "scikit-learn": "scikit-learn",
    "sklearn": "scikit-learn",

    # Databases
    "postgres": "postgresql",
    "postgresql": "postgresql",
    "mongo db": "mongodb",
    "mongodb": "mongodb",
}


def normalize_skill(skill: str) -> str:
    """Normalize skill names before comparison."""

    normalized = skill.strip().lower()

    normalized = re.sub(
        r"\s+",
        " ",
        normalized
    )

    normalized = SKILL_ALIASES.get(
        normalized,
        normalized
    )

    return normalized


def parse_job_listing(job_text: str) -> dict:
    """Convert one MCP job listing into a structured object."""

    title_company_match = re.search(
        r"\d+\.\s*\*\*(.*?)\*\*\s+at\s+([^\n]+)",
        job_text
    )

    experience_match = re.search(
        r"Experience:\s*(.*?)\s*\|",
        job_text,
        re.IGNORECASE
    )

    location_match = re.search(
        r"Location:\s*(.*?)\s*\|\s*Skills:",
        job_text,
        re.IGNORECASE
    )

    skills_match = re.search(
        r"Skills:\s*([^\n]+)",
        job_text,
        re.IGNORECASE
    )

    apply_match = re.search(
        r"Apply:\s*(https?://\S+)",
        job_text,
        re.IGNORECASE
    )

    if not title_company_match:
        return {}

    required_skills = []

    if skills_match:
        required_skills = [
            skill.strip()
            for skill in skills_match.group(1).split(",")
            if skill.strip()
        ]

    return {
        "title": title_company_match.group(1).strip(),
        "company": title_company_match.group(2).strip(),
        "experience": (
            experience_match.group(1).strip()
            if experience_match else None
        ),
        "location": (
            location_match.group(1).strip()
            if location_match else None
        ),
        "required_skills": required_skills,
        "application_link": (
            apply_match.group(1).strip()
            if apply_match else None
        )
    }


def calculate_job_match(
    resume_skills: list,
    job: dict
) -> dict:
    """Calculate skill overlap and identify missing skills."""

    normalized_resume_skills = {
        normalize_skill(skill)
        for skill in resume_skills
    }

    required_skills = job.get("required_skills", [])

    matching_skills = []
    missing_skills = []

    for skill in required_skills:
        normalized_job_skill = normalize_skill(skill)

        if normalized_job_skill in normalized_resume_skills:
            matching_skills.append(skill)
        else:
            missing_skills.append(skill)

    total_required = len(required_skills)

    match_percentage = (
        round(
            len(matching_skills) / total_required * 100,
            2
        )
        if total_required > 0 else None
    )

    return {
        **job,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage
    }


def match_jobs_with_resume(
    resume_skills: list,
    mcp_result: dict
) -> list:
    """Parse MCP results and rank jobs by skill match."""

    content_items = mcp_result.get("content") or []

    jobs = []

    for content in content_items:
        job_blocks = re.split(
            r"\n\s*(?=\d+\.\s*\*\*)",
            content.strip()
        )

        for block in job_blocks:
            job = parse_job_listing(block)

            if not job:
                continue

            matched_job = calculate_job_match(
                resume_skills,
                job
            )

            jobs.append(matched_job)

    jobs.sort(
        key=lambda job: (
            job["match_percentage"] is not None,
            job["match_percentage"] or 0
        ),
        reverse=True
    )

    return jobs
