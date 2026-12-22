"use client";

import { FormEvent, useState } from "react";

type TenantUser = { id: number; email: string; phone: string | null; role: string; is_active: boolean };
type Invite = { email: string; activation_token: string; expires_at: string };

export default function TenantUsers({ slug }: { slug: string }) {
  const [users, setUsers] = useState<TenantUser[]>([]);
  const [message, setMessage] = useState("");
  const [activationUrl, setActivationUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

  async function refresh() {
    try {
      const response = await fetch(`${api}/api/tenant/${encodeURIComponent(slug)}/users`, { credentials: "include" });
      if (!response.ok) {
        setMessage("Sign in as this business’s Admin to manage users.");
        return;
      }
      setUsers((await response.json()) as TenantUser[]);
    } catch {
      setMessage("User management is unavailable right now.");
    } finally { setLoading(false); }
  }

  async function invite(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    setActivationUrl("");
    const data = new FormData(event.currentTarget);
    try {
      const response = await fetch(`${api}/api/tenant/${encodeURIComponent(slug)}/invitations`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: data.get("email"), phone: data.get("phone") || null }),
      });
      if (!response.ok) {
        setMessage("Invitation failed. Check your access and the email address.");
        return;
      }
      const invite = (await response.json()) as Invite;
      const url = new URL("/activate", window.location.origin);
      url.searchParams.set("tenant_slug", slug);
      url.searchParams.set("token", invite.activation_token);
      setActivationUrl(url.toString());
      setMessage(`Invite created for ${invite.email}. Copy the activation link and deliver it securely; it expires in 24 hours.`);
      (event.target as HTMLFormElement).reset();
      await refresh();
    } catch {
      setMessage("Invitation service is unavailable right now.");
    }
  }

  async function setActive(user: TenantUser) {
    const response = await fetch(`${api}/api/tenant/${encodeURIComponent(slug)}/users/${user.id}`, {
      method: "PATCH",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ is_active: !user.is_active }),
    });
    setMessage(response.ok ? `Account ${user.is_active ? "deactivated" : "reactivated"}.` : "Could not change this account status.");
    if (response.ok) await refresh();
  }

  return (
    <section className="mt-8 space-y-8">
      <form onSubmit={invite} className="flex flex-col gap-4 rounded-xl border border-zinc-200 p-5">
        <h2 className="text-lg font-semibold">Invite a user</h2>
        <label className="flex flex-col gap-2 text-sm font-medium">
          Email
          <input name="email" type="email" autoComplete="email" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" />
        </label>
        <label className="flex flex-col gap-2 text-sm font-medium">
          Phone (optional)
          <input name="phone" type="tel" autoComplete="tel" className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" />
        </label>
        <button className="self-start rounded-lg bg-blue-700 px-5 py-3 font-medium text-white">Create invitation</button>
        <p aria-live="polite" className="text-sm text-zinc-700">{message}</p>
        {activationUrl && (
          <label className="flex flex-col gap-2 text-sm font-medium">
            One-time activation link
            <input readOnly value={activationUrl} onFocus={(event) => event.currentTarget.select()} className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" />
          </label>
        )}
      </form>
      <div>
        <div className="flex items-center justify-between gap-4">
          <h2 className="text-lg font-semibold">Tenant users</h2>
          <button type="button" onClick={() => void refresh()} className="rounded-lg border border-zinc-300 px-4 py-2 text-sm font-medium">Refresh list</button>
        </div>
        {loading ? <p className="mt-3 text-sm text-zinc-600">Loading…</p> : (
          <ul className="mt-3 divide-y divide-zinc-200 rounded-xl border border-zinc-200">
            {users.map((user) => <li key={user.email} className="flex justify-between gap-4 px-4 py-3 text-sm"><span>{user.email}</span><span className="text-zinc-500">{user.role} · {user.is_active ? "active" : "inactive"}</span>{user.role === "USER" && <button type="button" onClick={() => void setActive(user)} className="text-blue-700 underline">{user.is_active ? "Deactivate" : "Reactivate"}</button>}</li>)}
            {users.length === 0 && <li className="px-4 py-3 text-sm text-zinc-500">No users found.</li>}
          </ul>
        )}
      </div>
    </section>
  );
}
