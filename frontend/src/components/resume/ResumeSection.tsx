"use client";
import { useState } from "react";
import { Upload } from "lucide-react";
import { JobList } from "@/components/jobs/JobList";
import { isResumeFile } from "@/lib/files";
import { matchResume } from "@/services/resumeService";
import type { Job } from "@/types/job";

export function ResumeSection() {
  const [jobs, setJobs] = useState<Job[] | null>(null);
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);

  async function upload(file?: File) {
    if (!file || busy) return;
    if (!isResumeFile(file)) return setStatus("Choose a PDF or DOCX file under 10 MB.");
    setBusy(true); setJobs(null); setStatus(`Scanning ${file.name}…`);
    try { setJobs((await matchResume(file)).jobs); setStatus(""); }
    catch (e) { setStatus((e as Error).message); }
    finally { setBusy(false); }
  }

  return (
    <section id="jobs" className="reveal mx-auto max-w-4xl scroll-mt-16 px-4 py-24">
      <h2 className="text-3xl font-bold">Jobs for your resume</h2>
      <label onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); upload(e.dataTransfer.files[0]); }}
        className="frame lift mt-6 block cursor-pointer rounded-2xl border-dashed p-10 text-center focus-within:outline-2 focus-within:outline-orange-300">
        <Upload aria-hidden className="mx-auto mb-3 text-orange-300" />
        <span className={busy ? "animate-pulse" : ""}>Upload your resume</span>
        <span className="mt-1 block text-sm text-zinc-400">PDF or Word (.docx), up to 10 MB</span>
        <input type="file" accept=".pdf,.docx" className="sr-only" onChange={e => { upload(e.target.files?.[0]); e.target.value = ""; }} />
      </label>
      {status && <p role="status" className="mt-4 text-orange-300">{status}</p>}
      {jobs?.length === 0 && <p className="mt-4">No matching jobs found for this resume.</p>}
      {jobs && <JobList jobs={jobs} />}
    </section>
  );
}
