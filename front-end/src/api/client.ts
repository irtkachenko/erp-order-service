import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Types
// ──────────────────────────────────────────────
export interface Client {
  id: number;
  name: string;
  email: string;
  phone: string | null;
}

export interface ClientCreate {
  name: string;
  email: string;
  phone?: string | null;
}

// ──────────────────────────────────────────────
//  API functions
// ──────────────────────────────────────────────
export async function getClients(): Promise<Client[]> {
  return request<Client[]>("/clients/");
}

export async function createClient(
  data: ClientCreate,
): Promise<Client> {
  return request<Client>("/clients/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}