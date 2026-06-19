const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!res.ok) {
    const body = await res.json();
    const errorText = body?.detail || `Помилка сервера: ${res.status}`;
    throw new Error(errorText);
  }

  return res.json();
}