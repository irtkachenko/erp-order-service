"use client";

import { useState, useEffect } from "react";
import { X, Plus, Minus, Loader2 } from "lucide-react";
import Big from "big.js";
import { getClients, Client } from "@/api/client";
import { getProducts, Product } from "@/api/product";
import { createOrder, OrderItemCreate } from "@/api/order";

interface OrderFormProps {
  onClose: () => void;
  onCreated: () => void;
}

interface SelectedItem {
  productId: number;
  quantity: number;
  price: number;
  name: string;
}

export default function OrderForm({ onClose, onCreated }: OrderFormProps) {
  const [clients, setClients] = useState<Client[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedClientId, setSelectedClientId] = useState<number | "">("");
  const [selectedItems, setSelectedItems] = useState<SelectedItem[]>([]);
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

  const total = selectedItems.reduce(
    (sum, item) => sum.plus(new Big(item.price).times(item.quantity)),
    new Big(0)
  );

  const handleQuantityChange = (product: Product, delta: number) => {
    setSelectedItems((prev) => {
      const existing = prev.find((item) => item.productId === product.id);
      if (existing) {
        const nextQty = existing.quantity + delta;
        if (nextQty <= 0) {
          return prev.filter((item) => item.productId !== product.id);
        }
        return prev.map((item) =>
          item.productId === product.id ? { ...item, quantity: nextQty } : item
        );
      } else if (delta > 0) {
        return [
          ...prev,
          {
            productId: product.id,
            quantity: 1,
            price: product.price,
            name: product.name,
          },
        ];
      }
      return prev;
    });
  };

  const handleSubmit = async () => {
    setError(null);

    if (!selectedClientId) {
      setError("Please select a client.");
      return;
    }
    if (selectedItems.length === 0) {
      setError("At least one product must be selected.");
      return;
    }

    setSubmitting(true);
    try {
      const items: OrderItemCreate[] = selectedItems.map((item) => ({
        product_id: item.productId,
        quantity: item.quantity,
      }));
      await createOrder({
        client_id: Number(selectedClientId),
        items,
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

        {/* Products List with Quantities */}
        <div className="mb-5">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Products
          </label>
          <div className="max-h-48 overflow-y-auto rounded-md border border-zinc-800 bg-zinc-900 p-1 space-y-1">
            {products.length === 0 && (
              <p className="p-3 text-center text-sm text-zinc-500">
                No products available. Create one first.
              </p>
            )}
            {products.map((p) => {
              const selected = selectedItems.find((item) => item.productId === p.id);
              const qty = selected ? selected.quantity : 0;
              return (
                <div
                  key={p.id}
                  className={`flex items-center justify-between rounded-md px-3 py-2 text-sm transition-colors ${
                    qty > 0
                      ? "bg-zinc-800/80 text-zinc-100"
                      : "text-zinc-400 hover:bg-zinc-800/20 hover:text-zinc-350"
                  }`}
                >
                  <div className="flex flex-col">
                    <span className="font-medium">{p.name}</span>
                    <span className="text-xs text-zinc-500">${p.price.toFixed(2)} each</span>
                  </div>

                  <div className="flex items-center gap-3">
                    {qty > 0 && (
                      <span className="text-xs font-mono text-zinc-400">
                        Sub: ${new Big(p.price).times(qty).toFixed(2)}
                      </span>
                    )}
                    <div className="flex items-center gap-1 bg-zinc-950 rounded-lg p-0.5 border border-zinc-800">
                      <button
                        type="button"
                        onClick={() => handleQuantityChange(p, -1)}
                        className="p-1 rounded-md text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200 disabled:opacity-30"
                        disabled={qty === 0}
                      >
                        <Minus size={14} />
                      </button>
                      <span className="w-8 text-center font-mono text-sm text-zinc-200">
                        {qty}
                      </span>
                      <button
                        type="button"
                        onClick={() => handleQuantityChange(p, 1)}
                        className="p-1 rounded-md text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200"
                      >
                        <Plus size={14} />
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Total */}
        <div className="mb-5 flex items-center justify-between border-t border-zinc-800 pt-3">
          <span className="text-sm font-medium text-zinc-400">Total Price</span>
          <span className="text-lg font-semibold text-zinc-50 tabular-nums">
            ${total.toFixed(2)}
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