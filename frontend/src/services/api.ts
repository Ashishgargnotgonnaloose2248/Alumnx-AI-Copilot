
const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

const SCOPE_1 = `${API_BASE}/api/scope-1`;

async function handleResponse<T>(
  response: Response,
  feature: string
): Promise<T> {
  if (!response.ok) {
    const data = await response.json().catch(() => null);

    const message =
      typeof data?.detail === "string"
        ? data.detail
        : `${feature} failed with error ${response.status}.`;

    throw new Error(message);
  }

  return response.json() as Promise<T>;
}

export async function request<T>(
  path: string,
  body?: unknown
): Promise<T> {
  const response = await fetch(`${SCOPE_1}${path}`, {
    method: body !== undefined ? "POST" : "GET",
    headers:
      body !== undefined
        ? { "Content-Type": "application/json" }
        : undefined,
    body: body !== undefined ? JSON.stringify(body) : undefined,
    cache: "no-store",
  });

  return handleResponse<T>(response, "Chat request");
}

export async function upload<T>(
  url: string,
  formData: FormData
): Promise<T> {
  const response = await fetch(`${API_BASE}${url}`, {
    method: "POST",
    body: formData,
  });

  return handleResponse<T>(response, "File upload");
}

export async function read<T>(
  response: Response,
  feature: string
): Promise<T> {
  return handleResponse<T>(response, feature);
}
