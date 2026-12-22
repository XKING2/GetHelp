import TenantServices from "./tenant-services";

export default async function TenantServicesPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return (
    <main className="mx-auto min-h-screen w-full max-w-3xl px-6 py-16">
      <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp Admin</p>
      <h1 className="mt-4 text-3xl font-semibold">Services</h1>
      <p className="mt-2 text-zinc-600">Configure the fixed-price service catalogue for this business.</p>
      <TenantServices slug={slug} />
    </main>
  );
}
