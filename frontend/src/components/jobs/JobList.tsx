
import { ExternalLink, MapPin, BriefcaseBusiness, CheckCircle2, AlertCircle } from "lucide-react";
import type { Job } from "@/types/job";

export function JobList({ jobs }: { jobs: Job[] }) {
  return (
    <div className="mt-6 grid gap-5 sm:grid-cols-2">
      {jobs.map((job, index) => (
        <article
          key={`${job.title}-${job.company}-${index}`}
          className="frame lift rounded-2xl p-5"
        >
          <div className="flex items-start justify-between gap-3">
            <div>
              <h3 className="font-semibold text-lg">{job.title}</h3>
              <p className="mt-1 text-sm text-zinc-400">{job.company || "Company not specified"}</p>
            </div>

            {job.score != null && (
              <div className="shrink-0 rounded-xl bg-orange-400/10 px-3 py-2 text-center">
                <p className="text-xl font-bold text-orange-300">
                  {job.score}%
                </p>
                <p className="text-xs text-zinc-400">Skill match</p>
              </div>
            )}
          </div>

          {(job.location || job.experience) && (
            <div className="mt-4 flex flex-wrap gap-4 text-xs text-zinc-400">
              {job.location && (
                <span className="flex items-center gap-1">
                  <MapPin size={14} /> {job.location}
                </span>
              )}
              {job.experience && (
                <span className="flex items-center gap-1">
                  <BriefcaseBusiness size={14} /> {job.experience}
                </span>
              )}
            </div>
          )}

          {job.match_summary && (
            <div className="mt-4">
              <h4 className="text-sm font-medium text-white">Why this matches</h4>
              <p className="mt-1 text-sm leading-relaxed text-zinc-400">
                {job.match_summary}
              </p>
            </div>
          )}

          {!!job.matched_skills?.length && (
            <div className="mt-4">
              <h4 className="flex items-center gap-2 text-sm font-medium text-emerald-300">
                <CheckCircle2 size={15} /> Matching skills
              </h4>
              <p className="mt-1 text-sm text-zinc-300">
                {job.matched_skills.join(", ")}
              </p>
            </div>
          )}

          {!!job.missing_skills?.length && (
            <div className="mt-4">
              <h4 className="flex items-center gap-2 text-sm font-medium text-orange-300">
                <AlertCircle size={15} /> Skill gaps
              </h4>
              <p className="mt-1 text-sm text-zinc-400">
                {job.missing_skills.join(", ")}
              </p>
            </div>
          )}

          {job.skill_gap_summary && (
            <p className="mt-3 text-xs leading-relaxed text-zinc-500">
              {job.skill_gap_summary}
            </p>
          )}

          {job.experience_note && (
            <p className="mt-3 text-xs leading-relaxed text-zinc-500">
              {job.experience_note}
            </p>
          )}

          {!!job.recommended_next_steps?.length && (
            <div className="mt-4 rounded-xl bg-white/3 p-3">
              <h4 className="text-sm font-medium">Recommended next steps</h4>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-zinc-400">
                {job.recommended_next_steps.map((step, stepIndex) => (
                  <li key={stepIndex}>{step}</li>
                ))}
              </ul>
            </div>
          )}

          {job.url.startsWith("https://") && (
            <a
              href={job.url}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-5 inline-flex items-center gap-2 text-sm font-medium text-orange-300 hover:text-orange-200"
            >
              View and apply <ExternalLink size={14} />
            </a>
          )}
        </article>
      ))}
    </div>
  );
}
