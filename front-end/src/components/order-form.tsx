"use client";

import { useState, useEffect } from "react";
import { X, Plus, Loader2 } from "lucide-react";
import { getClients, Client } from "@/api/client";
import { getProducts, Product } from "@/api/product";
import { createOrder } from "@/api/order";

interface OrderFormProps {
  onClose: () => void;
  onCreated: () => void;
}

interface SelectedProduct {
  product_id: number;
  quantity: number;
}

export default function OrderForm({ onClose, onCreated }: OrderFormProps) {
  const [clients, setClients] = useState<Client[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedClientId, setSelectedClientId] = useState<number | "">("");
  const [selectedProducts, setSelectedProducts] = useState<SelectedProduct[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    Promise.all([getClients(), getProducts()])
      .then(([c, p]) => {
        setClients(c);
        setProducts(p);
      })
      .catch((err) => setError(err.message));
  }, []);

  const isSelected = (productId: number) =>
    selectedProducts.some((sp) => sp.product_id === productId);

  const toggleProduct = (productId: number) => {
    setSelectedProducts((prev) =>
      isSelected(productId)
        ? prev.filter((sp) => sp.product_id !== productId)
        : [...prev, { product_id: productId, quantity: 1 }],
    );
  };

  const updateQuantity = (productId: number, quantity: number) => {
    setSelectedProducts((prev) =>
      prev.map((sp) =>
        sp.product_id === productId ? { ...sp, quantity: Math.max(1, quantity) } : sp,
      ),
    );
  };

  const productMap = new Map(products.map((p) => [p.id, p]));

  const subtotal = selectedProducts.reduce((sum, sp) => {
    const p = productMap.get(sp.product_id);
    return sum + (p ? p.price * sp.quantity : 0);
  }, 0);

  const handleSubmit = async () => {
    setError(null);

    if (!selectedClientId) {
      setError("Please select a client.");
      return;
    }
    if (selectedProducts.length === 0) {
      setError("At least one product must be selected.");
      return;
    }

    setSubmitting(true);
    try {
      await createOrder({
        client_id: Number(selectedClientId),
        products: selectedProducts,
      });
      onCreated();
      onClose();
    } catch (err: any) {
      setError(err.message || "Failed to create order.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-lg rounded-xl border border-zinc-800 bg-zinc-950 p-6 shadow-2xl animate-slide-up">
        {/* Header */}
        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-zinc-50">New Order</h2>
          <button
            onClick={onClose}
            className="rounded-md p-1 text-zinc-500 transition-colors hover:bg-zinc-800 hover:text-zinc-300"
          >
            <X size={18} />
          </button>
        </div>

        {/* Error */}
        {error && (
          <div className="mb-4 rounded-md border border-red-900 bg-red-950/50 px-3 py-2 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Client select */}
        <div className="mb-4">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Client
          </label>
          <select
            value={selectedClientId}
            onChange={(e) =>
              setSelectedClientId(e.target.value ? Number(e.target.value) : "")
            }
            className="w-full rounded-md border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 outline-none transition-colors focus:border-zinc-600"
          >
            <option value="">Select a client…</option>
            {clients.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name} — {c.email}
              </option>
            ))}
          </select>
        </div>

        {/* Products multi-select */}
        <div className="mb-5">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Products
          </label>
          <div className="max-h-56 overflow-y-auto rounded-md border border-zinc-800 bg-zinc-900 p-1">
            {products.length === 0 && (
              <p className="p-3 text-center text-sm text-zinc-500">
                No products available. Create one first.
              </p>
            )}
            {products.map((p) => {
              const checked = isSelected(p.id);
              const sel = selectedProducts.find((sp) => sp.product_id === p.id);
              return (
                <div
                  key={p.id}
                  className={`flex items-center justify-between rounded-md px-3 py-2 text-sm transition-colors ${
                    checked
                      ? "bg-zinc-800 text-zinc-100"
                      : "text-zinc-400 hover:bg-zinc-800/50 hover:text-zinc-300"
                  }`}
                >
                  <label className="flex items-center gap-2 flex-1 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleProduct(p.id)}
                      className="h-4 w-4 rounded border-zinc-700 bg-zinc-800 text-accent-blue accent-blue-500"
                    />
                    <span>{p.name}</span>
                  </label>
                  <div className="flex items-center gap-2">
                    {checked && (
                      <div className="flex items-center gap-1">
                        <button
                          type="button"
                          onClick={() =>
                            updateQuantity(p.id, (sel?.quantity ?? 1) - 1)
                          }
                          className="flex h-6 w-6 items-center justify-center rounded bg-zinc-700 text-xs text-zinc-300 hover:bg-zinc-600 disabled:opacity-30"
                          disabled={(sel?.quantity ?? 1) <= 1}
                        >
                          −
                        </button>
                        <span className="w-6 text-center tabular-nums text-zinc-200">
                          {sel?.quantity ?? 1}
                        </span>
                        <button
                          type="button"
                          onClick={() =>
                            updateQuantity(p.id, (sel?.quantity ?? 1) + 1)
                          }
                          className="flex h-6 w-6 items-center justify-center rounded bg-zinc-700 text-xs text-zinc-300 hover:bg-zinc-600"
                        >
                          +
                        </button>
                      </div>
                    )}
                    <span className="tabular-nums text-zinc-500 w-16 text-right">
                      ${p.price.toFixed(2)}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Subtotal */}
        <div className="mb-5 flex items-center justify-between border-t border-zinc-800 pt-3">
          <span className="text-sm font-medium text-zinc-400">Subtotal</span>
          <span className="text-lg font-semibold text-zinc-50 tabular-nums">
            ${subtotal.toFixed(2)}
          </span>
        </div>

        {/* Actions */}
        <div className="flex items-center justify-end gap-3">
          <button
            onClick={onClose}
            className="rounded-md px-4 py-2 text-sm font-medium text-zinc-400 transition-colors hover:bg-zinc-800 hover:text-zinc-300"
          >
            Cancel
          </button>
          <button
            onClick={handleSubmit}
            disabled={submitting}
            className="flex items-center gap-2 rounded-md bg-zinc-50 px-4 py-2 text-sm font-medium text-zinc-950 transition-colors hover:bg-zinc-200 disabled:opacity-50"
          >
            {submitting ? (
              <Loader2 size={16} className="animate-spin" />
            ) : (
              <Plus size={16} />
            )}
            {submitting ? "Creating…" : "Create Order"}
          </button>
        </div>
      </div>
    </div>
  );
}