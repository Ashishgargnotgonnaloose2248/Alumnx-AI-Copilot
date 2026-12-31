
def add_match_explanations(
    jobs: list,
    resume_analysis: dict
) -> list:
    """
    Add explanations and actionable recommendations
    to each ranked job using deterministic logic.
    """

    experience_years = resume_analysis.get("experience_years")
    candidate_experience = resume_analysis.get("experience", [])

    for job in jobs:
        matching_skills = job.get("matching_skills", [])
        missing_skills = job.get("missing_skills", [])
        match_percentage = job.get("match_percentage")
        job_experience = job.get("experience")

        # 1. Explain why the job matches.
        if matching_skills:
            matched_text = ", ".join(matching_skills[:5])

            match_summary = (
                f"Your resume contains {len(matching_skills)} "
                f"of the skills listed for this role: {matched_text}."
            )
        else:
            match_summary = (
                "No direct overlap was detected between your "
                "extracted resume skills and this job's listed skills."
            )

        if match_percentage is not None:
            match_summary += (
                f" The skill overlap score is {match_percentage}%."
            )

        job["match_summary"] = match_summary

        # 2. Explain missing skills.
        if missing_skills:
            missing_text = ", ".join(missing_skills)

            skill_gap_summary = (
                f"The job listing mentions these skills, "
                f"which were not detected in your resume: {missing_text}."
            )
        else:
            skill_gap_summary = (
                "All skills listed in this job description "
                "were detected in your resume."
            )

        job["skill_gap_summary"] = skill_gap_summary

        # 3. Suggest next steps.
        recommendations = []

        if missing_skills:
            recommendations.append(
                "Review the missing skills and prioritize the ones "
                "you genuinely know or want to develop."
            )

            recommendations.append(
                "If you have relevant experience with any missing skill, "
                "add concrete project or internship evidence to your resume."
            )
        else:
            recommendations.append(
                "Highlight projects and internship experience that "
                "demonstrate the listed skills."
            )

        recommendations.append(
            "Review the complete job description before applying "
            "to confirm that you meet its other requirements."
        )

        job["recommended_next_steps"] = recommendations

        # 4. Explain experience requirements without making assumptions.
        if job_experience:
            if "fresher" in job_experience.lower():
                experience_note = (
                    "The listing describes this role as suitable for freshers."
                )
            else:
                experience_note = (
                    f"The job listing specifies this experience requirement: "
                    f"{job_experience}."
                )
        else:
            experience_note = (
                "The job listing does not provide a clearly parsed "
                "experience requirement."
            )

        if experience_years is None:
            experience_note += (
                " Your total experience duration could not be "
                "confirmed from the resume."
            )
        else:
            experience_note += (
                f" Your resume indicates approximately "
                f"{experience_years} years of experience."
            )

        if candidate_experience:
            experience_note += (
                f" The resume also contains "
                f"{len(candidate_experience)} experience entries."
            )

        job["experience_note"] = experience_note

    return jobs
