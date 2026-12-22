import TenantUsers from "./tenant-users";

export default async function TenantUsersPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return (
    <main className="mx-auto min-h-screen w-full max-w-3xl px-6 py-16">
      <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp Admin</p>
      <h1 className="mt-4 text-3xl font-semibold">Users</h1>
      <p className="mt-2 text-zinc-600">Invite and view users in this business.</p>
      <TenantUsers slug={slug} />
    </main>
  );
}
