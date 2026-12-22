"use client";

import { FormEvent, useState } from "react";

export default function LoginForm({ slug }: { slug: string }) {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setMessage("");
    const data = new FormData(event.currentTarget);
    const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
    try {
      const response = await fetch(`${api}/api/auth/login`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tenant_slug: slug,
          email: data.get("email"),
          password: data.get("password"),
        }),
      });
      setMessage(response.ok ? "Signed in. Your session is active in this browser." : "Sign-in failed. Check your details and try again.");
    } catch {
      setMessage("The sign-in service is unavailable. Please try again shortly.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="mt-8 flex flex-col gap-4">
      <label className="flex flex-col gap-2 text-sm font-medium">
        Email
        <input name="email" type="email" autoComplete="email" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" />
      </label>
      <label className="flex flex-col gap-2 text-sm font-medium">
        Password
        <input name="password" type="password" autoComplete="current-password" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" />
      </label>
      <button disabled={busy} className="mt-2 rounded-lg bg-blue-700 px-5 py-3 font-medium text-white disabled:opacity-60">
        {busy ? "Signing in…" : "Sign in"}
      </button>
      <p aria-live="polite" className="min-h-6 text-sm text-zinc-700">{message}</p>
    </form>
  );
}
