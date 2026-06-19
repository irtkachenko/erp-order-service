import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Types
// ──────────────────────────────────────────────
export interface Client {
  id:    number;
  name:  string;
  email: string;
  phone: string | null;
}

export interface ClientCreate {
  name:   string;
  email:  string;
  phone?: string | null;
}

export interface ClientUpdate {
  name?:  string;
  email?: string;
  phone?: string | null;
}

// ──────────────────────────────────────────────
//  API functions
// ──────────────────────────────────────────────
export async function getClients(options?: RequestInit): Promise<Client[]> {
  return request<Client[]>("/clients/", options);
}

export async function createClient(data: ClientCreate): Promise<Client> {
  return request<Client>("/clients/", { method: "POST", body: JSON.stringify(data) });
}

export async function updateClient(id: number, data: ClientUpdate): Promise<Client> {
  return request<Client>(`/clients/${id}`, { method: "PATCH", body: JSON.stringify(data) });
}

export async function deleteClient(id: number): Promise<void> {
  return request<void>(`/clients/${id}`, { method: "DELETE" });
}