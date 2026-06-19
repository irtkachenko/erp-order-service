import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Types
// ──────────────────────────────────────────────
export interface OrderProductItem {
  id: number;
  name: string;
  price: number;
}

export interface Order {
  id: number;
  client_id: number;
  total_price: number;
  products: OrderProductItem[];
}

export interface OrderCreate {
  client_id: number;
  product_ids: number[];
}

// ──────────────────────────────────────────────
//  API functions
// ──────────────────────────────────────────────
export async function getOrders(): Promise<Order[]> {
  return request<Order[]>("/orders/");
}

export async function createOrder(
  data: OrderCreate,
): Promise<Order> {
  return request<Order>("/orders/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getOrdersByClientId(
  clientId: number,
): Promise<Order[]> {
  return request<Order[]>(`/orders/${clientId}/orders/`);
}