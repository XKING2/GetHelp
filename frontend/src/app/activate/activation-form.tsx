"use client";

import { FormEvent, useEffect, useState } from "react";

export default function ActivationForm({ tenantSlug, token }: { tenantSlug: string; token: string }) {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const url = new URL(window.location.href);
    if (url.searchParams.has("token")) {
      url.searchParams.delete("token");
      window.history.replaceState({}, "", url.toString());
    }
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setMessage("");
    const data = new FormData(event.currentTarget);
    const password = String(data.get("password") ?? "");
    if (password !== data.get("confirm-password")) {
      setMessage("Passwords do not match.");
      setBusy(false);
      return;
    }
    const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
    try {
      const response = await fetch(`${api}/api/activation`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tenant_slug: tenantSlug, token, password }),
      });
      setMessage(response.ok ? "Account activated. You can now sign in." : "This activation link is invalid or expired.");
    } catch {
      setMessage("The activation service is unavailable. Please try again shortly.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="mt-8 flex flex-col gap-4">
      <label className="flex flex-col gap-2 text-sm font-medium">
        New password
        <input name="password" type="password" minLength={12} maxLength={128} autoComplete="new-password" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" />
      </label>
      <label className="flex flex-col gap-2 text-sm font-medium">
        Confirm password
        <input name="confirm-password" type="password" minLength={12} maxLength={128} autoComplete="new-password" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" />
      </label>
      <button disabled={busy || !tenantSlug || !token} className="mt-2 rounded-lg bg-blue-700 px-5 py-3 font-medium text-white disabled:opacity-60">
        {busy ? "Activating…" : "Activate account"}
      </button>
      <p aria-live="polite" className="min-h-6 text-sm text-zinc-700">{message}</p>
    </form>
  );
}
