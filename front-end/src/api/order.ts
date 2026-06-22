import Big from "big.js";
import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Типи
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
//  Функції API
// ──────────────────────────────────────────────
export async function getOrders(
  skip: number = 0,
  limit: number = 50,
  options?: RequestInit,
): Promise<Order[]> {
  return request<Order[]>(`/orders/?skip=${skip}&limit=${limit}`, options);
}

export async function getOrdersByClientId(
  clientId: number,
  skip: number = 0,
  limit: number = 50,
  options?: RequestInit,
): Promise<Order[]> {
  return request<Order[]>(`/orders/?client_id=${clientId}&skip=${skip}&limit=${limit}`, options);
}

export async function createOrder(data: OrderCreate): Promise<Order> {
  return request<Order>("/orders/", { method: "POST", body: JSON.stringify(data) });
}

export async function deleteOrder(id: number): Promise<void> {
  return request<void>(`/orders/${id}`, { method: "DELETE" });
}

/**
 * Безпечно сумує ціни у форматі рядка (напр. "12.50") за допомогою big.js.
 * Уникає неточностей чисел з плаваючою комою у JavaScript.
 */
export function sumStringPrices(prices: string[]): string {
  const total = prices.reduce((acc, price) => {
    return acc.plus(new Big(price || "0"));
  }, new Big(0));
  return total.toFixed(2);
}