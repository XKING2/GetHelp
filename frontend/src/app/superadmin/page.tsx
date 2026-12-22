import SuperadminConsole from "./superadmin-console";

export default function SuperadminPage() {
  return (
    <main className="mx-auto min-h-screen w-full max-w-3xl px-6 py-16">
      <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp Superadmin</p>
      <h1 className="mt-4 text-3xl font-semibold">Business onboarding</h1>
      <p className="mt-2 text-zinc-600">Create a tenant, then invite its first Admin to activate their own account.</p>
      <SuperadminConsole />
    </main>
  );
}
