"use client";

import { useState, useEffect, useCallback } from "react";
import { Plus, DollarSign, ShoppingCart, Users } from "lucide-react";
import { getOrders, Order } from "@/api/order";
import { getClients, Client } from "@/api/client";
import OrderForm from "@/components/order-form";

export default function Dashboard() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);

  const fetchData = useCallback(async () => {
    setLoading(true);
    const timeout = setTimeout(() => {
      setLoading(false);
      setOrders([]);
      setClients([]);
    }, 8000);
    try {
      const [o, c] = await Promise.all([getOrders(), getClients()]);
      clearTimeout(timeout);
      setOrders(o);
      setClients(c);
    } catch {
      clearTimeout(timeout);
      setOrders([]);
      setClients([]);
    } finally {
      clearTimeout(timeout);
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const totalRevenue = orders.reduce((sum, o) => sum + o.total_price, 0);
  const totalOrders = orders.length;
  const activeClients = clients.length;

  const stats = [
    {
      label: "Total Revenue",
      value: `$${totalRevenue.toFixed(2)}`,
      icon: DollarSign,
    },
    {
      label: "Total Orders",
      value: String(totalOrders),
      icon: ShoppingCart,
    },
    {
      label: "Active Clients",
      value: String(activeClients),
      icon: Users,
    },
  ];

  return (
    <div className="p-8 animate-fade-in">
      {/* Header */}
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-zinc-50">
            Orders
          </h1>
          <p className="mt-1 text-sm text-zinc-500">
            Manage and track all customer orders
          </p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 rounded-lg bg-zinc-50 px-4 py-2 text-sm font-medium text-zinc-950 transition-all hover:bg-zinc-200 active:scale-[0.97]"
        >
          <Plus size={16} strokeWidth={2.5} />
          New Order
        </button>
      </div>

      {/* Stats cards */}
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
              <p className="text-2xl font-semibold tabular-nums text-zinc-50">
                {stat.value}
              </p>
            </div>
          );
        })}
      </div>

      {/* Orders table */}
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/30">
        <div className="border-b border-zinc-800 px-5 py-3">
          <h2 className="text-sm font-medium text-zinc-400">
            All Orders
          </h2>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-16">
            <div className="h-5 w-5 animate-spin rounded-full border-2 border-zinc-700 border-t-zinc-400" />
          </div>
        ) : orders.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <ShoppingCart size={32} className="mb-3 text-zinc-700" strokeWidth={1} />
            <p className="text-sm font-medium text-zinc-500">No orders yet</p>
            <p className="mt-1 text-xs text-zinc-600">
              Create your first order to get started.
            </p>
          </div>
        ) : (
          <table className="w-full">
            <thead>
              <tr className="border-b border-zinc-800 text-left text-xs font-medium uppercase tracking-wider text-zinc-500">
                <th className="px-5 py-3">ID</th>
                <th className="px-5 py-3">Client</th>
                <th className="px-5 py-3">Products</th>
                <th className="px-5 py-3 text-right">Total</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order, idx) => (
                <tr
                  key={order.id}
                  className="border-b border-zinc-800/50 text-sm transition-colors last:border-0 hover:bg-zinc-800/30"
                  style={{ animationDelay: `${idx * 30}ms` }}
                >
                  <td className="px-5 py-3.5 font-mono text-xs text-zinc-500">
                    #{order.id}
                  </td>
                  <td className="px-5 py-3.5 font-medium text-zinc-200">
                    {clients.find((c) => c.id === order.client_id)?.name ??
                      `Client #${order.client_id}`}
                  </td>
                  <td className="px-5 py-3.5 text-zinc-400">
                    {order.products
                      .map((p) => (p.quantity > 1 ? `${p.name} ×${p.quantity}` : p.name))
                      .join(", ")}
                  </td>
                  <td className="px-5 py-3.5 text-right font-medium tabular-nums text-zinc-100">
                    ${order.total_price.toFixed(2)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Order creation modal */}
      {showForm && (
        <OrderForm onClose={() => setShowForm(false)} onCreated={fetchData} />
      )}
    </div>
  );
}