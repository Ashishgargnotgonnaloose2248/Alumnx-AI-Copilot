
from scope_2.app.services.mcp_client import call_mcp_tool


async def search_jobs_for_resume(
    resume_text: str,
    top_n: int = 10
) -> dict:
    """
    Search Alumnx Jobs using the extracted resume text.
    """

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not isinstance(top_n, int) or not 1 <= top_n <= 50:
        raise ValueError("top_n must be between 1 and 50.")

    result = await call_mcp_tool(
        tool_name="search_jobs_by_resume",
        arguments={
            "resumeText": resume_text,
            "topN": top_n
        }
    )

    return result


async def search_jobs_by_keyword(
    keyword: str,
    top_n: int = 10
) -> dict:
    """
    Search Alumnx Jobs using a specific keyword.
    """

    if not keyword or not keyword.strip():
        raise ValueError("Search keyword cannot be empty.")

    if not isinstance(top_n, int) or not 1 <= top_n <= 50:
        raise ValueError("top_n must be between 1 and 50.")

    result = await call_mcp_tool(
        tool_name="search_jobs_by_keyword",
        arguments={
            "keyword": keyword.strip(),
            "topN": top_n
        }
    )

    return result
