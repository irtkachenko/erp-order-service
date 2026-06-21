"use client";

import { useState, useEffect, useCallback } from "react";
import { Plus, Users, Mail, Phone, X, Loader2, ShoppingBag, Edit2, Trash2 } from "lucide-react";
import { getClients, createClient, updateClient, deleteClient, Client, ClientCreate } from "@/api/client";
import { getOrdersByClientId, Order } from "@/api/order";

export default function ClientsPage() {
  const [clients, setClients] = useState<Client[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingClient, setEditingClient] = useState<Client | null>(null);

  const fetchClients = useCallback(async (signal?: AbortSignal) => {
    try {
      const data = await getClients({ signal });
      setClients(data);
    } catch (err: any) {
      if (err.name !== "AbortError") {
        setClients([]);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    fetchClients(controller.signal);
    return () => controller.abort();
  }, [fetchClients]);

  const handleDeleteClient = async (id: number) => {
    if (!confirm("Are you sure you want to delete this client?")) return;
    try {
      await deleteClient(id);
      setClients((prev) => prev.filter((c) => c.id !== id));
    } catch (err: any) {
      alert(err.message || "Failed to delete client.");
    }
  };

  return (
    <div className="p-8 animate-fade-in">
      {/* Заголовок */}
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-zinc-50">
            Clients
          </h1>
          <p className="mt-1 text-sm text-zinc-500">
            Manage your customer base
          </p>
        </div>
        <button
          onClick={() => setShowForm(true)}
          className="flex items-center gap-2 rounded-lg bg-zinc-50 px-4 py-2 text-sm font-medium text-zinc-950 transition-all hover:bg-zinc-200 active:scale-[0.97]"
        >
          <Plus size={16} strokeWidth={2.5} />
          New Client
        </button>
      </div>

      {/* Список клієнтів */}
      <div className="rounded-xl border border-zinc-800 bg-zinc-900/30">
        <div className="border-b border-zinc-800 px-5 py-3">
          <h2 className="text-sm font-medium text-zinc-400">All Clients</h2>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-16">
            <div className="h-5 w-5 animate-spin rounded-full border-2 border-zinc-700 border-t-zinc-400" />
          </div>
        ) : clients.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <Users size={32} className="mb-3 text-zinc-700" strokeWidth={1} />
            <p className="text-sm font-medium text-zinc-500">No clients yet</p>
            <p className="mt-1 text-xs text-zinc-600">
              Create your first client to get started.
            </p>
          </div>
        ) : (
          <table className="w-full">
            <thead>
              <tr className="border-b border-zinc-800 text-left text-xs font-medium uppercase tracking-wider text-zinc-500">
                <th className="px-5 py-3">ID</th>
                <th className="px-5 py-3">Name</th>
                <th className="px-5 py-3">Email</th>
                <th className="px-5 py-3">Phone</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {clients.map((client, idx) => (
                <ClientRow
                  key={client.id}
                  client={client}
                  idx={idx}
                  onEdit={() => setEditingClient(client)}
                  onDelete={() => handleDeleteClient(client.id)}
                />
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Модальне вікно створення клієнта */}
      {showForm && (
        <CreateClientModal
          onClose={() => setShowForm(false)}
          onCreated={() => fetchClients()}
        />
      )}

      {/* Модальне вікно редагування клієнта */}
      {editingClient && (
        <EditClientModal
          client={editingClient}
          onClose={() => setEditingClient(null)}
          onUpdated={() => fetchClients()}
        />
      )}
    </div>
  );
}

function ClientRow({
  client,
  idx,
  onEdit,
  onDelete,
}: {
  client: Client;
  idx: number;
  onEdit: () => void;
  onDelete: () => void;
}) {
  const [showOrders, setShowOrders] = useState(false);
  const [orders, setOrders] = useState<Order[] | null>(null);
  const [loadingOrders, setLoadingOrders] = useState(false);

  const toggleOrders = async (e: React.MouseEvent) => {
    // Не перемикаємо рядок, якщо натиснуто кнопки
    const target = e.target as HTMLElement;
    if (target.closest("button")) return;

    if (showOrders) {
      setShowOrders(false);
      return;
    }
    if (orders === null) {
      setLoadingOrders(true);
      try {
        const data = await getOrdersByClientId(client.id);
        setOrders(data);
      } catch {
        setOrders([]);
      } finally {
        setLoadingOrders(false);
      }
    }
    setShowOrders(true);
  };

  return (
    <>
      <tr
        className="border-b border-zinc-800/50 text-sm transition-colors last:border-0 hover:bg-zinc-800/30 cursor-pointer"
        style={{ animationDelay: `${idx * 30}ms` }}
        onClick={toggleOrders}
      >
        <td className="px-5 py-3.5 font-mono text-xs text-zinc-500">
          #{client.id}
        </td>
        <td className="px-5 py-3.5 font-medium text-zinc-200">{client.name}</td>
        <td className="px-5 py-3.5 text-zinc-400">
          <span className="flex items-center gap-1.5">
            <Mail size={13} className="text-zinc-600" />
            {client.email}
          </span>
        </td>
        <td className="px-5 py-3.5 text-zinc-400">
          {client.phone ? (
            <span className="flex items-center gap-1.5">
              <Phone size={13} className="text-zinc-600" />
              {client.phone}
            </span>
          ) : (
            <span className="text-zinc-600">—</span>
          )}
        </td>
        <td className="px-5 py-3.5 text-right">
          <div className="flex items-center justify-end gap-2">
            <button
              onClick={onEdit}
              className="rounded-md p-1.5 text-zinc-400 transition-colors hover:bg-zinc-800 hover:text-zinc-200"
              title="Edit Client"
            >
              <Edit2 size={14} />
            </button>
            <button
              onClick={onDelete}
              className="rounded-md p-1.5 text-zinc-500 transition-colors hover:bg-red-950/40 hover:text-red-400"
              title="Delete Client"
            >
              <Trash2 size={14} />
            </button>
          </div>
        </td>
      </tr>
      {showOrders && (
        <tr>
          <td colSpan={5} className="px-5 pb-3 bg-zinc-950/20">
            <div className="rounded-lg border border-zinc-800 bg-zinc-900/60 p-4">
              <h3 className="mb-3 flex items-center gap-2 text-xs font-medium uppercase tracking-wider text-zinc-500">
                <ShoppingBag size={13} />
                Orders for {client.name}
              </h3>
              {loadingOrders ? (
                <div className="flex items-center justify-center py-4">
                  <div className="h-4 w-4 animate-spin rounded-full border-2 border-zinc-700 border-t-zinc-400" />
                </div>
              ) : orders && orders.length > 0 ? (
                <div className="space-y-2">
                  {orders.map((order) => (
                    <div
                      key={order.id}
                      className="flex items-center justify-between rounded-md bg-zinc-800/50 px-4 py-2.5 text-sm"
                    >
                      <div className="flex items-center gap-3">
                        <span className="font-mono text-xs text-zinc-500">
                          #{order.id}
                        </span>
                        <span className="text-zinc-300">
                          {order.items.map((item) => `${item.name} (x${item.quantity})`).join(", ")}
                        </span>
                      </div>
                      <span className="font-medium tabular-nums text-zinc-100">
                        ${order.total_price}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-zinc-600">No orders found for this client.</p>
              )}
            </div>
          </td>
        </tr>
      )}
    </>
  );
}

function CreateClientModal({
  onClose,
  onCreated,
}: {
  onClose: () => void;
  onCreated: () => void;
}) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async () => {
    setError(null);

    if (!name.trim()) {
      setError("Name is required.");
      return;
    }
    if (!email.trim()) {
      setError("Email is required.");
      return;
    }

    setSubmitting(true);
    try {
      const data: ClientCreate = {
        name: name.trim(),
        email: email.trim(),
        phone: phone.trim() || null,
      };
      await createClient(data);
      onCreated();
      onClose();
    } catch (err: any) {
      setError(err.message || "Failed to create client.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-md rounded-xl border border-zinc-800 bg-zinc-950 p-6 shadow-2xl animate-slide-up">
        {/* Заголовок */}
        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-zinc-50">New Client</h2>
          <button
            onClick={onClose}
            className="rounded-md p-1 text-zinc-500 transition-colors hover:bg-zinc-800 hover:text-zinc-300"
          >
            <X size={18} />
          </button>
        </div>

        {/* Помилка */}
        {error && (
          <div className="mb-4 rounded-md border border-red-900 bg-red-950/50 px-3 py-2 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Ім'я */}
        <div className="mb-4">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Name
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="John Doe"
            className="w-full rounded-md border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 outline-none transition-colors placeholder:text-zinc-600 focus:border-zinc-600"
          />
        </div>

        {/* Електронна пошта */}
        <div className="mb-4">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Email
          </label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="john@example.com"
            className="w-full rounded-md border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 outline-none transition-colors placeholder:text-zinc-600 focus:border-zinc-600"
          />
        </div>

        {/* Телефон */}
        <div className="mb-5">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Phone <span className="text-zinc-600">(optional)</span>
          </label>
          <input
            type="text"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            placeholder="+1 234 567 890"
            className="w-full rounded-md border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 outline-none transition-colors placeholder:text-zinc-600 focus:border-zinc-600"
          />
        </div>

        {/* Дії */}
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
            {submitting ? "Creating…" : "Create Client"}
          </button>
        </div>
      </div>
    </div>
  );
}

function EditClientModal({
  client,
  onClose,
  onUpdated,
}: {
  client: Client;
  onClose: () => void;
  onUpdated: () => void;
}) {
  const [name, setName] = useState(client.name);
  const [email, setEmail] = useState(client.email);
  const [phone, setPhone] = useState(client.phone || "");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async () => {
    setError(null);

    if (!name.trim()) {
      setError("Name is required.");
      return;
    }
    if (!email.trim()) {
      setError("Email is required.");
      return;
    }

    setSubmitting(true);
    try {
      await updateClient(client.id, {
        name: name.trim(),
        email: email.trim(),
        phone: phone.trim() || null,
      });
      onUpdated();
      onClose();
    } catch (err: any) {
      setError(err.message || "Failed to update client.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="w-full max-w-md rounded-xl border border-zinc-800 bg-zinc-950 p-6 shadow-2xl animate-slide-up">
        {/* Заголовок */}
        <div className="mb-5 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-zinc-50">Edit Client</h2>
          <button
            onClick={onClose}
            className="rounded-md p-1 text-zinc-500 transition-colors hover:bg-zinc-800 hover:text-zinc-300"
          >
            <X size={18} />
          </button>
        </div>

        {/* Помилка */}
        {error && (
          <div className="mb-4 rounded-md border border-red-900 bg-red-950/50 px-3 py-2 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Ім'я */}
        <div className="mb-4">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Name
          </label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full rounded-md border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 outline-none transition-colors focus:border-zinc-600"
          />
        </div>

        {/* Електронна пошта */}
        <div className="mb-4">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Email
          </label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded-md border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 outline-none transition-colors focus:border-zinc-600"
          />
        </div>

        {/* Телефон */}
        <div className="mb-5">
          <label className="mb-1.5 block text-xs font-medium text-zinc-400 uppercase tracking-wider">
            Phone <span className="text-zinc-600">(optional)</span>
          </label>
          <input
            type="text"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            className="w-full rounded-md border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100 outline-none transition-colors focus:border-zinc-600"
          />
        </div>

        {/* Дії */}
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
            {submitting ? "Saving…" : "Save Changes"}
          </button>
        </div>
      </div>
    </div>
  );
}
