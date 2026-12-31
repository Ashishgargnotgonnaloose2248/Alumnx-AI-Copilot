
export type Job = {
  title: string;
  company?: string;
  url: string;
  score?: number;
  matched_skills?: string[];
  missing_skills?: string[];
  experience?: string | null;
  location?: string | null;
  match_summary?: string;
  skill_gap_summary?: string;
  recommended_next_steps?: string[];
  experience_note?: string;
};
