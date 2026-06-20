import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Types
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
//  API functions
// ──────────────────────────────────────────────
export async function getProducts(options?: RequestInit): Promise<Product[]> {
  return request<Product[]>("/products/", options);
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