"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { login, register } from "@/lib/api";

export default function AuthForm({ mode }: { mode: "login" | "register" }) {
  const router = useRouter();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setBusy(true);
    const data = new FormData(event.currentTarget);

    try {
      if (mode === "register") {
        await register({
          full_name: String(data.get("full_name")),
          email: String(data.get("email")),
          password: String(data.get("password")),
        });
      } else {
        await login({
          email: String(data.get("email")),
          password: String(data.get("password")),
        });
      }
      router.replace("/dashboard");
      router.refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  const isRegister = mode === "register";
  return (
    <main className="grid min-h-screen place-items-center px-6 py-12">
      <section className="glass w-full max-w-md rounded-3xl p-8 sm:p-10">
        <Link href="/" className="text-sm font-semibold text-cyan-300">
          ← AI Context Intelligence Hub
        </Link>
        <h1 className="mt-8 text-3xl font-bold">
          {isRegister ? "Create your account" : "Welcome back"}
        </h1>
        <p className="mt-2 text-sm text-slate-400">
          {isRegister
            ? "Start building secure shared memory with your team."
            : "Sign in to access your workspaces."}
        </p>

        <form onSubmit={handleSubmit} className="mt-8 space-y-5">
          {isRegister && (
            <label className="block text-sm text-slate-300">
              Full name
              <input
                name="full_name"
                required
                minLength={2}
                maxLength={120}
                autoComplete="name"
                className="field mt-2"
                placeholder="Santhosh Kumar"
              />
            </label>
          )}
          <label className="block text-sm text-slate-300">
            Email
            <input
              name="email"
              type="email"
              required
              autoComplete="email"
              className="field mt-2"
              placeholder="you@example.com"
            />
          </label>
          <label className="block text-sm text-slate-300">
            Password
            <input
              name="password"
              type="password"
              required
              minLength={isRegister ? 8 : 1}
              maxLength={128}
              autoComplete={isRegister ? "new-password" : "current-password"}
              className="field mt-2"
              placeholder={isRegister ? "At least 8 characters" : "Your password"}
            />
          </label>
          {error && (
            <p role="alert" className="rounded-xl bg-red-500/10 p-3 text-sm text-red-300">
              {error}
            </p>
          )}
          <button disabled={busy} className="primary-button w-full" type="submit">
            {busy
              ? "Please wait…"
              : isRegister
                ? "Create account"
                : "Sign in"}
          </button>
        </form>
        <p className="mt-6 text-center text-sm text-slate-400">
          {isRegister ? "Already registered?" : "New to the Hub?"}{" "}
          <Link
            href={isRegister ? "/login" : "/register"}
            className="font-semibold text-cyan-300 hover:text-cyan-200"
          >
            {isRegister ? "Sign in" : "Create an account"}
          </Link>
        </p>
      </section>
    </main>
  );
}
