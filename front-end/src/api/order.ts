import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Types
// ──────────────────────────────────────────────
export interface OrderItemResponse {
  product_id: number;
  name:       string;
  quantity:   number;
  unit_price: string;
}

export interface Order {
  id:          number;
  client_id:   number;
  total_price: string;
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

/**
 * Safely sum string-formatted prices (e.g. "12.50") using integer cents arithmetic.
 * Avoids JavaScript float imprecision.
 */
export function sumStringPrices(prices: string[]): string {
  const totalCents = prices.reduce((acc, price) => {
    const [rub, kop = "00"] = price.split(".");
    return acc + parseInt(rub, 10) * 100 + parseInt(kop.padEnd(2, "0"), 10);
  }, 0);
  return (totalCents / 100).toFixed(2);
}

export async function getOrdersByClientId(
  clientId: number,
  options?: RequestInit,
): Promise<Order[]> {
  return request<Order[]>(`/clients/${clientId}/orders`, options);
}
