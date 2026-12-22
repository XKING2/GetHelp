"use client";

import { FormEvent, useState } from "react";

type Service = { id: number; name: string; description: string | null; estimated_duration_minutes: number; price: string; currency: string; is_active: boolean };

export default function TenantServices({ slug }: { slug: string }) {
  const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
  const [services, setServices] = useState<Service[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function refresh() {
    setBusy(true);
    try {
      const response = await fetch(`${api}/api/tenant/${encodeURIComponent(slug)}/services`, { credentials: "include" });
      if (!response.ok) {
        setMessage("Sign in as this business’s Admin to manage services.");
        return;
      }
      setServices((await response.json()) as Service[]);
      setMessage("");
    } catch {
      setMessage("Service management is unavailable right now.");
    } finally {
      setBusy(false);
    }
  }

  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    setBusy(true);
    try {
      const response = await fetch(`${api}/api/tenant/${encodeURIComponent(slug)}/services`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: data.get("name"), description: data.get("description") || null,
          estimated_duration_minutes: Number(data.get("duration")),
          price: data.get("price"), currency: data.get("currency"), is_active: true,
        }),
      });
      if (!response.ok) {
        setMessage("Could not create the service. Check the fields and try again.");
        return;
      }
      form.reset();
      await refresh();
    } catch {
      setMessage("Service management is unavailable right now.");
    } finally {
      setBusy(false);
    }
  }

  async function toggle(service: Service) {
    setBusy(true);
    try {
      const response = await fetch(`${api}/api/tenant/${encodeURIComponent(slug)}/services/${service.id}`, {
        method: "PUT", credentials: "include", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...service, is_active: !service.is_active }),
      });
      setMessage(response.ok ? "Service status updated." : "Could not update this service.");
      if (response.ok) await refresh();
    } catch {
      setMessage("Service management is unavailable right now.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="mt-8 space-y-8">
      <form onSubmit={create} className="flex flex-col gap-4 rounded-xl border border-zinc-200 p-5">
        <h2 className="text-lg font-semibold">Add a service</h2>
        <label className="flex flex-col gap-2 text-sm font-medium">Name<input name="name" maxLength={120} required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <label className="flex flex-col gap-2 text-sm font-medium">Description (optional)<textarea name="description" maxLength={1000} className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <div className="grid gap-4 sm:grid-cols-3">
          <label className="flex flex-col gap-2 text-sm font-medium">Duration (minutes)<input name="duration" type="number" min={1} max={1440} required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
          <label className="flex flex-col gap-2 text-sm font-medium">Fixed price<input name="price" type="number" min={0} step="0.01" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
          <label className="flex flex-col gap-2 text-sm font-medium">Currency code<input name="currency" minLength={3} maxLength={3} required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal uppercase" /></label>
        </div>
        <button disabled={busy} className="self-start rounded-lg bg-blue-700 px-5 py-3 font-medium text-white disabled:opacity-60">Add service</button>
      </form>
      <div className="flex items-center justify-between gap-4"><h2 className="text-lg font-semibold">Current services</h2><button type="button" disabled={busy} onClick={() => void refresh()} className="rounded-lg border border-zinc-300 px-4 py-2 text-sm font-medium">Load / refresh</button></div>
      <p aria-live="polite" className="text-sm text-zinc-700">{message}</p>
      <ul className="divide-y divide-zinc-200 rounded-xl border border-zinc-200">
        {services.map((service) => <li key={service.id} className="flex flex-wrap items-center justify-between gap-3 px-4 py-4"><div><p className="font-medium">{service.name}</p><p className="mt-1 text-sm text-zinc-600">{service.estimated_duration_minutes} min · {service.currency} {service.price} · {service.is_active ? "Active" : "Inactive"}</p></div><button type="button" disabled={busy} onClick={() => void toggle(service)} className="text-sm text-blue-700 underline">{service.is_active ? "Deactivate" : "Reactivate"}</button></li>)}
        {services.length === 0 && <li className="px-4 py-3 text-sm text-zinc-500">Load the list to see configured services.</li>}
      </ul>
    </section>
  );
}
