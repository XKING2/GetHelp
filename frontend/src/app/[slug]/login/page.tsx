import LoginForm from "./login-form";

export default async function LoginPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  return (
    <main className="mx-auto flex min-h-screen w-full max-w-md flex-col justify-center px-6 py-12">
      <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">GetHelp</p>
      <h1 className="mt-4 text-3xl font-semibold">Sign in</h1>
      <p className="mt-2 text-zinc-600">Continue to your business account.</p>
      <LoginForm slug={slug} />
    </main>
  );
}
