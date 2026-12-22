import Link from "next/link";
import { notFound } from "next/navigation";

type Tenant = { slug: string; name: string };
type Service = { id: number; name: string; description: string | null; estimated_duration_minutes: number; price: string; currency: string };

export default async function BusinessPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
  let response: Response;
  try {
    response = await fetch(`${api}/api/public/tenants/${encodeURIComponent(slug)}`, {
      cache: "no-store",
    });
  } catch {
    return (
      <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-4 px-6">
        <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp</p>
        <h1 className="text-3xl font-semibold">Business page unavailable</h1>
        <p className="text-zinc-600">We could not load this business right now. Please try again shortly.</p>
      </main>
    );
  }
  if (response.status === 404) notFound();
  if (!response.ok) {
    return (
      <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-4 px-6">
        <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp</p>
        <h1 className="text-3xl font-semibold">Business page unavailable</h1>
        <p className="text-zinc-600">We could not load this business right now. Please try again shortly.</p>
      </main>
    );
  }
  const tenant = (await response.json()) as Tenant;
  let services: Service[] = [];
  try {
    const catalog = await fetch(`${api}/api/public/tenants/${encodeURIComponent(slug)}/services`, { cache: "no-store" });
    if (catalog.ok) services = (await catalog.json()) as Service[];
  } catch {
    services = [];
  }

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-3xl flex-col px-6 py-20">
      <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp</p>
      <h1 className="mt-4 text-4xl font-semibold tracking-tight">{tenant.name}</h1>
      <p className="mt-3 max-w-xl text-lg text-zinc-600">Book a service with this business.</p>
      <div className="mt-10 flex flex-wrap gap-3">
        <Link className="rounded-lg bg-blue-700 px-5 py-3 font-medium text-white hover:bg-blue-800" href={`/${tenant.slug}/login`}>
          Sign in to book
        </Link>
        <Link className="rounded-lg border border-zinc-300 px-5 py-3 font-medium hover:bg-zinc-50" href={`/${tenant.slug}/admin/users`}>
          Admin user management
        </Link>
        <Link className="rounded-lg border border-zinc-300 px-5 py-3 font-medium hover:bg-zinc-50" href={`/${tenant.slug}/admin/services`}>
          Admin services
        </Link>
      </div>
      <section className="mt-12">
        <h2 className="text-xl font-semibold">Services</h2>
        {services.length === 0 ? <p className="mt-3 text-sm text-zinc-500">This business has not published services yet.</p> : (
          <ul className="mt-4 grid gap-3 sm:grid-cols-2">
            {services.map((service) => <li key={service.id} className="rounded-xl border border-zinc-200 p-5"><h3 className="font-semibold">{service.name}</h3>{service.description && <p className="mt-2 text-sm text-zinc-600">{service.description}</p>}<p className="mt-4 text-sm text-zinc-700">{service.estimated_duration_minutes} minutes · {service.currency} {service.price}</p></li>)}
          </ul>
        )}
      </section>
      <p className="mt-auto pt-20 text-sm text-zinc-500">Booking will be available after scheduling and availability rules are finalized.</p>
    </main>
  );
}
