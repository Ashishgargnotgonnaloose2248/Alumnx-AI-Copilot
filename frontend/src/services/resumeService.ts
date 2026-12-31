
import type { Job } from "@/types/job";
import { upload } from "./api";

type BackendJob = {
  title: string;
  company?: string;
  experience?: string | null;
  location?: string | null;
  required_skills?: string[];
  application_link?: string | null;
  matching_skills?: string[];
  missing_skills?: string[];
  match_percentage?: number | null;
  match_summary?: string;
  skill_gap_summary?: string;
  recommended_next_steps?: string[];
  experience_note?: string;
};

type BackendResumeResponse = {
  success: boolean;
  filename: string;
  resume_analysis: {
    skills: string[];
    education: unknown[];
    experience: unknown[];
    experience_years: number | null;
    total_skills_found: number;
  };
  total_jobs_found: number;
  matching_jobs: BackendJob[];
};

export type ResumeMatchResponse = {
  jobs: Job[];
  resume_analysis: BackendResumeResponse["resume_analysis"];
  total_jobs_found: number;
};

export async function matchResume(
  file: File
): Promise<ResumeMatchResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await upload<BackendResumeResponse>(
    "/api/scope-2/analyze-resume?top_n=10",
    formData
  );

  return {
    jobs: response.matching_jobs.map((job) => ({
      title: job.title,
      company: job.company,
      url: job.application_link || "",
      score: job.match_percentage ?? undefined,
      matched_skills: job.matching_skills || [],
      missing_skills: job.missing_skills || [],
      experience: job.experience,
      location: job.location,
      match_summary: job.match_summary,
      skill_gap_summary: job.skill_gap_summary,
      recommended_next_steps: job.recommended_next_steps || [],
      experience_note: job.experience_note,
    })),
    resume_analysis: response.resume_analysis,
    total_jobs_found: response.total_jobs_found,
  };
}
