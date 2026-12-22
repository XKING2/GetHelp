"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

type Identity = { email: string; role: string; tenant_slug: string | null };
type Invite = { email: string; activation_token: string; expires_at: string };

export default function SuperadminConsole() {
  const router = useRouter();
  const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
  const [identity, setIdentity] = useState<Identity | null>(null);
  const [message, setMessage] = useState("");
  const [activationUrl, setActivationUrl] = useState("");
  const [tenantSlug, setTenantSlug] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    async function loadIdentity() {
      try {
        const response = await fetch(`${api}/api/auth/me`, { credentials: "include" });
        if (!response.ok) {
          router.replace("/superadmin/login");
          return;
        }
        const value = (await response.json()) as Identity;
        if (value.role !== "SUPERADMIN") {
          await fetch(`${api}/api/auth/logout`, { method: "POST", credentials: "include" });
          router.replace("/superadmin/login");
          return;
        }
        setIdentity(value);
      } catch {
        setMessage("Could not verify your session. Refresh this page or sign in again.");
      }
    }
    void loadIdentity();
  }, [api, router]);

  async function createTenant(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const target = event.currentTarget;
    const form = new FormData(target);
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch(`${api}/api/admin/tenants`, {
        method: "POST", credentials: "include", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug: form.get("slug"), name: form.get("name") }),
      });
      if (!response.ok) {
        setMessage("Tenant creation failed. Check the name, slug, and your access.");
        return;
      }
      const tenant = (await response.json()) as { slug: string; name: string };
      setTenantSlug(tenant.slug);
      setMessage(`Tenant ${tenant.name} created at /${tenant.slug}. Invite its Admin below.`);
      target.reset();
    } catch {
      setMessage("Tenant service is unavailable right now.");
    } finally {
      setBusy(false);
    }
  }

  async function inviteAdmin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const target = event.currentTarget;
    const form = new FormData(target);
    setBusy(true);
    setActivationUrl("");
    setMessage("");
    try {
      const slug = String(form.get("tenant_slug") ?? "").trim();
      const response = await fetch(`${api}/api/admin/invitations`, {
        method: "POST", credentials: "include", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tenant_slug: slug, email: form.get("email"), phone: form.get("phone") || null }),
      });
      if (!response.ok) {
        setMessage("Admin invitation failed. Check the tenant, email, and your access.");
        return;
      }
      const invite = (await response.json()) as Invite;
      const url = new URL("/activate", window.location.origin);
      url.searchParams.set("tenant_slug", slug);
      url.searchParams.set("token", invite.activation_token);
      setActivationUrl(url.toString());
      setMessage(`Admin invitation created for ${invite.email}. Deliver this link securely; it expires in 24 hours.`);
      target.reset();
      setTenantSlug("");
    } catch {
      setMessage("Invitation service is unavailable right now.");
    } finally {
      setBusy(false);
    }
  }

  async function logout() {
    await fetch(`${api}/api/auth/logout`, { method: "POST", credentials: "include" });
    router.replace("/superadmin/login");
  }

  if (!identity) return <p role="status" className="mt-8 text-sm text-zinc-600">{message || "Checking Superadmin session…"}</p>;
  return (
    <section className="mt-8 space-y-8">
      <div className="flex items-center justify-between gap-4 rounded-xl border border-zinc-200 p-4"><p className="text-sm text-zinc-700">Signed in as {identity.email}</p><button type="button" onClick={() => void logout()} className="rounded-lg border border-zinc-300 px-4 py-2 text-sm">Sign out</button></div>
      <form onSubmit={createTenant} className="flex flex-col gap-4 rounded-xl border border-zinc-200 p-5">
        <h2 className="text-lg font-semibold">Create business tenant</h2>
        <label className="flex flex-col gap-2 text-sm font-medium">Business name<input name="name" maxLength={160} required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <label className="flex flex-col gap-2 text-sm font-medium">URL slug<input name="slug" pattern="[a-z0-9]+(?:-[a-z0-9]+)*" maxLength={63} required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /><span className="font-normal text-zinc-500">Lowercase letters and numbers, separated by single hyphens.</span></label>
        <button disabled={busy} className="self-start rounded-lg bg-blue-700 px-5 py-3 font-medium text-white disabled:opacity-60">Create tenant</button>
      </form>
      <form onSubmit={inviteAdmin} className="flex flex-col gap-4 rounded-xl border border-zinc-200 p-5">
        <h2 className="text-lg font-semibold">Invite tenant Admin</h2>
        <label className="flex flex-col gap-2 text-sm font-medium">Tenant slug<input name="tenant_slug" value={tenantSlug} onChange={(event) => setTenantSlug(event.target.value)} maxLength={63} required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <label className="flex flex-col gap-2 text-sm font-medium">Admin email<input name="email" type="email" autoComplete="email" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <label className="flex flex-col gap-2 text-sm font-medium">Phone (optional)<input name="phone" type="tel" autoComplete="tel" className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <button disabled={busy} className="self-start rounded-lg bg-blue-700 px-5 py-3 font-medium text-white disabled:opacity-60">Create Admin invitation</button>
        <p aria-live="polite" className="text-sm text-zinc-700">{message}</p>
        {activationUrl && <label className="flex flex-col gap-2 text-sm font-medium">One-time activation link<input readOnly value={activationUrl} onFocus={(event) => event.currentTarget.select()} className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>}
      </form>
    </section>
  );
}
