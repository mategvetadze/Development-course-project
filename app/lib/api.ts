const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export function apiUrl(path: string) {
  if (typeof window !== "undefined") return `/service${path}`;
  return `${API_URL.replace(/\/$/, "")}${path}`;
}

export async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(apiUrl(path), { ...options, credentials: "include", cache: "no-store",
    headers: { "Content-Type": "application/json", "X-Requested-With": "CareerCards", ...options.headers } });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(apiError(data, "მოთხოვნა ვერ შესრულდა. შეამოწმეთ კავშირი და სცადეთ ხელახლა."));
  return data as T;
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
