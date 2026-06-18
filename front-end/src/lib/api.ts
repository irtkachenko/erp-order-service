const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ──────────────────────────────────────────────
//  Types (mirrors backend Pydantic schemas)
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
//  Generic helpers
// ──────────────────────────────────────────────
const REQUEST_TIMEOUT = 8000; // 8 seconds

async function request<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT);

  try {
    const res = await fetch(`${API_BASE}${path}`, {
      headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      ...options,
    });

    if (!res.ok) {
      const body = await res.json().catch(() => null);
      const detail =
        body?.detail || `Request failed with status ${res.status}`;
      throw new Error(detail);
    }

    return res.json();
  } finally {
    clearTimeout(timeoutId);
  }
}

// ──────────────────────────────────────────────
//  Clients
// ──────────────────────────────────────────────
export async function getClients(): Promise<Client[]> {
  // FastAPI generate_client_orders returns list, but we need a list endpoint.
  // The backend has no GET /clients/ yet, so we return empty for now.
  // Will be extended later.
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

// ──────────────────────────────────────────────
//  Products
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

// ──────────────────────────────────────────────
//  Orders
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