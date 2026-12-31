
import type { Stats } from "@/types/analytics";
import { read } from "./api";

const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export async function getStats(): Promise<Stats> {
  const response = await fetch(
    `${API_BASE}/api/scope-3/analytics/`,
    { cache: "no-store" }
  );

  return read<Stats>(response, "Analytics");
}
