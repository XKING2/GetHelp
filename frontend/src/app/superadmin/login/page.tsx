"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";

export default function SuperadminLoginPage() {
  const router = useRouter();
  const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setMessage("");
    try {
      const response = await fetch(`${api}/api/auth/login`, {
        method: "POST", credentials: "include", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email: form.get("email"), password: form.get("password") }),
      });
      if (!response.ok) {
        setMessage("Sign-in failed. Check your details and try again.");
        return;
      }
      const identity = await fetch(`${api}/api/auth/me`, { credentials: "include" });
      if (!identity.ok || (await identity.json()).role !== "SUPERADMIN") {
        await fetch(`${api}/api/auth/logout`, { method: "POST", credentials: "include" });
        setMessage("This console is available to Superadmin accounts only.");
        return;
      }
      router.push("/superadmin");
    } catch {
      setMessage("Sign-in service is unavailable right now.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-md flex-col justify-center px-6 py-12">
      <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp</p>
      <h1 className="mt-4 text-3xl font-semibold">Superadmin sign in</h1>
      <p className="mt-2 text-zinc-600">Manage business tenants and Admin invitations.</p>
      <form onSubmit={submit} className="mt-8 flex flex-col gap-4 rounded-xl border border-zinc-200 p-5">
        <label className="flex flex-col gap-2 text-sm font-medium">Email<input name="email" type="email" autoComplete="username" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <label className="flex flex-col gap-2 text-sm font-medium">Password<input name="password" type="password" autoComplete="current-password" required className="rounded-lg border border-zinc-300 px-3 py-3 font-normal" /></label>
        <button disabled={busy} className="rounded-lg bg-blue-700 px-5 py-3 font-medium text-white disabled:opacity-60">{busy ? "Signing in…" : "Sign in"}</button>
        <p aria-live="polite" className="text-sm text-zinc-700">{message}</p>
      </form>
    </main>
  );
}
