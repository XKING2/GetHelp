import ActivationForm from "./activation-form";

export default async function ActivatePage({
  searchParams,
}: {
  searchParams: Promise<{ tenant_slug?: string; token?: string }>;
}) {
  const query = await searchParams;
  return (
    <main className="mx-auto flex min-h-screen w-full max-w-md flex-col justify-center px-6 py-12">
      <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp</p>
      <h1 className="mt-4 text-3xl font-semibold">Activate your account</h1>
      <p className="mt-2 text-zinc-600">Choose a password to finish setting up your invited account.</p>
      <ActivationForm tenantSlug={query.tenant_slug ?? ""} token={query.token ?? ""} />
    </main>
  );
}
