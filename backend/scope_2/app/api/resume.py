
from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from scope_2.app.services.resume_service import process_resume
from scope_2.app.services.job_service import search_jobs_for_resume
from scope_2.app.services.job_matcher import match_jobs_with_resume
from scope_2.app.services.match_explainer import add_match_explanations


router = APIRouter(
    prefix="/api/scope-2",
    tags=["Scope 2 - Resume and Jobs"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/analyze-resume")
async def analyze_resume_endpoint(
    file: UploadFile = File(...),
    top_n: int = Query(default=10, ge=1, le=50)
):
    """
    Upload a resume, analyze it, find matching jobs,
    rank jobs, and generate match explanations.
    """

    try:
        file_bytes = await file.read(MAX_FILE_SIZE + 1)

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume file size cannot exceed 10 MB."
            )

        resume_result = process_resume(
            file_bytes=file_bytes,
            filename=file.filename or ""
        )

        jobs_result = await search_jobs_for_resume(
            resume_text=resume_result["resume_text"],
            top_n=top_n
        )

        matched_jobs = match_jobs_with_resume(
            resume_skills=resume_result["analysis"]["skills"],
            mcp_result=jobs_result
        )

        explained_jobs = add_match_explanations(
            jobs=matched_jobs,
            resume_analysis=resume_result["analysis"]
        )

        return {
            "success": True,
            "filename": resume_result["filename"],
            "resume_analysis": resume_result["analysis"],
            "total_jobs_found": len(explained_jobs),
            "matching_jobs": explained_jobs
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:
        raise

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Job search service failed: {error}"
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing the resume."
        )

    finally:
        await file.close()
