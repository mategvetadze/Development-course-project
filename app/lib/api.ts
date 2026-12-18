import { browserLocale, interfaceError, responseError } from "./translations";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export function apiUrl(path: string) {
  if (typeof window !== "undefined") return `/service${path}`;
  return `${API_URL.replace(/\/$/, "")}${path}`;
}

export async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const locale = browserLocale();
  const headers = new Headers({"Content-Type": "application/json", "X-Requested-With": "CareerCards", "Accept-Language": locale});
  new Headers(options.headers).forEach((value, key) => headers.set(key, value));
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), options.body instanceof Blob ? 60_000 : 30_000);
  try {
    const res = await fetch(apiUrl(path), {...options, signal: options.signal || controller.signal, credentials: "include", cache: "no-store", headers});
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new APIError(res.status, responseError(res.status,data,locale), typeof data.detail === "object" ? data.detail?.code : undefined);
    return data as T;
  } catch (error) {
    if (error instanceof APIError) throw error;
    throw new APIError(0, interfaceError(error, locale));
  } finally { clearTimeout(timeout); }
}

export class APIError extends Error {
  constructor(public status: number, message: string, public code?: string) { super(message); this.name = "APIError"; }
}

export { API_URL };

export function apiError(data: { error?: unknown; detail?: unknown }, fallback: string): string {
  if (typeof data.detail === "string") return data.detail;
  if (typeof data.error === "string") return data.error;
  if (Array.isArray(data.detail)) {
    const messages = data.detail.map((item) => {
      const path = Array.isArray(item.loc) ? item.loc.filter((part: unknown) => part !== "body").join(".") : "";
      return typeof item.msg === "string" ? `${path ? `${path}: ` : ""}${item.msg}` : "";
    }).filter(Boolean);
    if (messages.length) return messages.join("; ");
  }
  return fallback;
}
