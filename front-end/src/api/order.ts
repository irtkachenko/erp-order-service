import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Types
// ──────────────────────────────────────────────
export interface OrderItemResponse {
  product_id: number;
  name:       string;
  quantity:   number;
  unit_price: number;
}

export interface Order {
  id:          number;
  client_id:   number;
  total_price: number;
  items:       OrderItemResponse[];
}

export interface OrderItemCreate {
  product_id: number;
  quantity:   number;
}

export interface OrderCreate {
  client_id: number;
  items:     OrderItemCreate[];
}

// ──────────────────────────────────────────────
//  API functions
// ──────────────────────────────────────────────
export async function getOrders(options?: RequestInit): Promise<Order[]> {
  return request<Order[]>("/orders/", options);
}

export async function createOrder(data: OrderCreate): Promise<Order> {
  return request<Order>("/orders/", { method: "POST", body: JSON.stringify(data) });
}

export async function deleteOrder(id: number): Promise<void> {
  return request<void>(`/orders/${id}`, { method: "DELETE" });
}

export async function getOrdersByClientId(
  clientId: number,
  options?: RequestInit,
): Promise<Order[]> {
  return request<Order[]>(`/clients/${clientId}/orders`, options);
}