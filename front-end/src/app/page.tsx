"use client";

import { useState, useEffect, useCallback } from "react";
import { Plus, DollarSign, ShoppingCart, Users, Trash2, ChevronDown } from "lucide-react";
import { getOrders, getOrdersByClientId, deleteOrder, Order, sumStringPrices } from "@/api/order";
import { getClients, Client } from "@/api/client";
import OrderForm from "@/components/order-form";

export default function Dashboard() {
  const [orders, setOrders]     = useState<Order[]>([]);
  const [clients, setClients]   = useState<Client[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading]   = useState(true);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [selectedClientId, setSelectedClientId] = useState<number | "all">("all");

  const fetchOrders = useCallback(async (clientId: number | "all", signal?: AbortSignal) => {
    try {
      if (clientId === "all") {
        return await getOrders({ signal });
      }
      return await getOrdersByClientId(clientId, { signal });
    } catch {
      return [];
    }
  }, []);

  const fetchData = useCallback(async () => {
    const controller = new AbortController();
    const timeoutId  = setTimeout(() => controller.abort(), 8000);

    setLoading(true);
    try {
      const [o, c] = await Promise.all([
        fetchOrders(selectedClientId, controller.signal),
        getClients({ signal: controller.signal }),
      ]);
      setOrders(o);
      setClients(c);
    } catch (err) {
      if (err instanceof Error && err.name !== "AbortError") {
        console.error("Failed to fetch data:", err.message);
      }
      setOrders([]);
      setClients([]);
    } finally {
      clearTimeout(timeoutId);
      setLoading(false);
    }
  }, [fetchOrders, selectedClientId]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleDeleteOrder = async (id: number) => {
    setDeletingId(id);
    try {
      await deleteOrder(id);
      setOrders((prev) => prev.filter((o) => o.id !== id));
    } catch (err) {
      console.error(err instanceof Error ? err.message : "Failed to delete order");
    } finally {
      setDeletingId(null);
    }
  };

  const totalRevenue  = sumStringPrices(orders.map((o) => o.total_price));
  const totalOrders   = orders.length;
  const activeClients = clients.length;

  const stats = [
    { label: "Total Revenue", value: `$${totalRevenue}`, icon: DollarSign },
    { label: "Total Orders",  value: String(totalOrders),           icon: ShoppingCart },
    { label: "Active Clients", value: String(activeClients),        icon: Users },
  ];

  return (
    <div className="p-8 animate-fade-in">
      {/* Заголовок */}
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-zinc-50">Orders</h1>
          <p className="mt-1 text-sm text-zinc-500">Manage and track all customer orders</p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 rounded-lg bg-zinc-50 px-4 py-2 text-sm font-medium text-zinc-950 transition-all hover:bg-zinc-200 active:scale-[0.97]"
        >
          <Plus size={16} strokeWidth={2.5} />
          New Order
        </button>
      </div>

      {/* Картки статистики */}
      <div className="mb-8 grid grid-cols-3 gap-4">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <div
              key={stat.label}
              className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-5 transition-colors hover:bg-zinc-900"
            >
              <div className="mb-2 flex items-center gap-2">
                <Icon size={15} className="text-zinc-500" strokeWidth={1.5} />
                <span className="text-xs font-medium uppercase tracking-wide text-zinc-500">
                  {stat.label}
                </span>
              </div>
              <p className="text-2xl font-semibold tabular-nums text-zinc-50">{stat.value}</p>
            </div>
          );
        })}
      </div>

      {/* Випадаючий фільтр клієнта + таблиця замовлень */}
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/30">
        <div className="flex items-center justify-between border-b border-zinc-800 px-5 py-3">
          <h2 className="text-sm font-medium text-zinc-400">Orders</h2>

          {/* Випадаючий фільтр клієнта */}
          <div className="relative">
            <select
              value={selectedClientId}
              onChange={(e) => {
                const val = e.target.value;
                setSelectedClientId(val === "all" ? "all" : Number(val));
              }}
              className="appearance-none rounded-md border border-zinc-700 bg-zinc-800 px-3 py-1.5 pr-8 text-xs text-zinc-300 outline-none transition-colors focus:border-zinc-500 cursor-pointer"
            >
              <option value="all">All Clients</option>
              {clients.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
            <ChevronDown
              size={14}
              className="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 text-zinc-500"
              strokeWidth={2}
            />
          </div>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-16">
            <div className="h-5 w-5 animate-spin rounded-full border-2 border-zinc-700 border-t-zinc-400" />
          </div>
        ) : orders.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <ShoppingCart size={32} className="mb-3 text-zinc-700" strokeWidth={1} />
            <p className="text-sm font-medium text-zinc-500">No orders yet</p>
            <p className="mt-1 text-xs text-zinc-600">Create your first order to get started.</p>
          </div>
        ) : (
          <table className="w-full">
            <thead>
              <tr className="border-b border-zinc-800 text-left text-xs font-medium uppercase tracking-wider text-zinc-500">
                <th className="px-5 py-3">ID</th>
                <th className="px-5 py-3">Client</th>
                <th className="px-5 py-3">Items</th>
                <th className="px-5 py-3 text-right">Total</th>
                <th className="px-5 py-3" />
              </tr>
            </thead>
            <tbody>
              {orders.map((order, idx) => (
                <tr
                  key={order.id}
                  className="border-b border-zinc-800/50 text-sm transition-colors last:border-0 hover:bg-zinc-800/30"
                  style={{ animationDelay: `${idx * 30}ms` }}
                >
                  <td className="px-5 py-3.5 font-mono text-xs text-zinc-500">#{order.id}</td>
                  <td className="px-5 py-3.5 font-medium text-zinc-200">
                    {clients.find((c) => c.id === order.client_id)?.name ??
                      `Client #${order.client_id}`}
                  </td>
                  <td className="px-5 py-3.5 text-zinc-400">
                    {order.items
                      .map((i) => (i.quantity > 1 ? `${i.name} ×${i.quantity}` : i.name))
                      .join(", ")}
                  </td>
                  <td className="px-5 py-3.5 text-right font-medium tabular-nums text-zinc-100">
                    ${order.total_price}
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    <button
                      onClick={() => handleDeleteOrder(order.id)}
                      disabled={deletingId === order.id}
                      aria-label={`Delete order #${order.id}`}
                      className="rounded-md p-1.5 text-zinc-600 transition-colors hover:bg-red-950/60 hover:text-red-400 disabled:opacity-40"
                    >
                      <Trash2 size={14} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Модальне вікно створення замовлення */}
      {showForm && (
        <OrderForm onClose={() => setShowForm(false)} onCreated={fetchData} />
      )}
    </div>
  );
}