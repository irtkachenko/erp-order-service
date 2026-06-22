import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Типи
// ──────────────────────────────────────────────
export interface Product {
  id:          number;
  sku:         string;
  name:        string;
  description: string | null;
  price:       string;
}

export interface ProductCreate {
  name:         string;
  description?: string | null;
  price:        number;
}

export interface ProductUpdate {
  name?:        string;
  description?: string | null;
  price?:       number;
}

// ──────────────────────────────────────────────
//  Функції API
// ──────────────────────────────────────────────
export async function getProducts(
  skip: number = 0,
  limit: number = 50,
  options?: RequestInit,
): Promise<Product[]> {
  return request<Product[]>(`/products/?skip=${skip}&limit=${limit}`, options);
}

export async function createProduct(data: ProductCreate): Promise<Product> {
  return request<Product>("/products/", { method: "POST", body: JSON.stringify(data) });
}

export async function updateProduct(id: number, data: ProductUpdate): Promise<Product> {
  return request<Product>(`/products/${id}`, { method: "PATCH", body: JSON.stringify(data) });
}

export async function deleteProduct(id: number): Promise<void> {
  return request<void>(`/products/${id}`, { method: "DELETE" });
}