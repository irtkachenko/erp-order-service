import { request } from "@/lib/api";

// ──────────────────────────────────────────────
//  Types
// ──────────────────────────────────────────────
export interface Product {
  id: number;
  sku: string;
  name: string;
  description: string | null;
  price: number;
}

export interface ProductCreate {
  name: string;
  description?: string | null;
  price: number;
}

// ──────────────────────────────────────────────
//  API functions
// ──────────────────────────────────────────────
export async function getProducts(): Promise<Product[]> {
  return request<Product[]>("/products/");
}

export async function createProduct(
  data: ProductCreate,
): Promise<Product> {
  return request<Product>("/products/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}