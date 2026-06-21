const API_BASE = process.env.NEXT_PUBLIC_API_URL;

if (!API_BASE) {
  throw new Error("NEXT_PUBLIC_API_URL is required");
}

export async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const detail = body?.detail;
    const errorText = Array.isArray(detail)
      ? (detail[0]?.msg ?? `Помилка сервера: ${res.status}`)
      : (detail ?? `Помилка сервера: ${res.status}`);
    throw new Error(errorText);
  }

  // 204 No Content — немає тіла для парсингу
  if (res.status === 204) return undefined as unknown as T;

  return res.json();
}
