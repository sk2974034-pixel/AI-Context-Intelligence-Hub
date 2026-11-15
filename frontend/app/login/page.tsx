"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { login } from "@/lib/api";
import {
  Eye,
  EyeOff,
  Loader2,
  Layers,
  AlertCircle,
  ArrowLeft,
  ShieldCheck,
  Zap,
  Sparkles,
  Database,
} from "lucide-react";

export default function LoginPage() {
  const router = useRouter();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!email.trim() || !password) {
      setError("Please provide both email and password.");
      return;
    }

    setError("");
    setLoading(true);

    try {
      await login({
        email: email.trim().toLowerCase(),
        password,
      });

      router.replace("/dashboard");
      router.refresh();
    } catch (err) {
      if (err instanceof Error) {
        const msg = err.message.toLowerCase();
        if (msg.includes("401") || msg.includes("unauthorized") || msg.includes("invalid email")) {
          setError("Unable to sign in. Please check your email and password.");
        } else if (msg.includes("inactive") || msg.includes("403")) {
          setError("This account is currently inactive. Please contact your workspace administrator.");
        } else if (msg.includes("network") || msg.includes("unable to reach")) {
          setError("Unable to connect to the backend server. Please verify your connection.");
        } else {
          setError(err.message);
        }
      } else {
        setError("Something went wrong on the server. Please try again.");
      }
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex bg-[#050913] text-slate-100">
      {/* Left Panel - Branding & Value Prop */}
      <div className="hidden lg:flex lg:w-1/2 relative bg-gradient-to-b from-[#070d1e] to-[#02050e] border-r border-slate-800/80 flex-col justify-between p-12 xl:p-16 overflow-hidden">
        {/* Glow Effects */}
        <div className="absolute top-[-20%] left-[-10%] w-[80%] h-[80%] rounded-full bg-cyan-600/15 blur-[140px] pointer-events-none" />
        <div className="absolute bottom-[-20%] right-[-10%] w-[80%] h-[80%] rounded-full bg-indigo-600/15 blur-[140px] pointer-events-none" />

        <div className="relative z-10">
          <Link href="/" className="inline-flex items-center gap-2.5 mb-16 group">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-500/20 border border-cyan-500/30 group-hover:border-cyan-400 transition-colors">
              <Layers className="h-5 w-5 text-cyan-400" />
            </div>
            <span className="text-xl font-bold tracking-tight text-white">
              Context<span className="text-cyan-400">Hub</span>
            </span>
          </Link>

          <h1 className="text-4xl xl:text-5xl font-extrabold text-white leading-tight tracking-tight mb-6">
            Shared AI memory & <br />
            <span className="bg-gradient-to-r from-cyan-400 via-sky-300 to-indigo-400 bg-clip-text text-transparent">
              grounded intelligence.
            </span>
          </h1>

          <p className="text-slate-400 text-base xl:text-lg max-w-md leading-relaxed">
            Connect autonomous AI agents and team members to searchable vector knowledge, sub-second semantic retrieval, and verified RAG pipelines.
          </p>
        </div>

        {/* Feature Highlights Card */}
        <div className="relative z-10 glass p-6 rounded-2xl border border-slate-800/90 bg-slate-900/60 max-w-lg shadow-2xl">
          <div className="grid grid-cols-2 gap-4">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-cyan-400">
                <Database className="h-4 w-4" />
              </div>
              <div>
                <p className="text-xs font-semibold text-slate-200">Qdrant Vector DB</p>
                <p className="text-[11px] text-slate-500">384-dim dense index</p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
                <Zap className="h-4 w-4" />
              </div>
              <div>
                <p className="text-xs font-semibold text-slate-200">Groq LLM Engine</p>
                <p className="text-[11px] text-slate-500">Grounded generation</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Right Panel - Login Card */}
      <div className="w-full lg:w-1/2 flex items-center justify-center p-6 sm:p-10 relative">
        <div className="absolute top-8 left-8">
          <Link
            href="/"
            className="inline-flex items-center gap-2 text-xs font-medium text-slate-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="h-4 w-4" /> Back to ContextHub
          </Link>
        </div>

        <div className="w-full max-w-md">
          <div className="mb-8">
            <h2 className="text-2xl sm:text-3xl font-bold tracking-tight text-white mb-2">
              Welcome back
            </h2>
            <p className="text-slate-400 text-sm">
              Sign in to your ContextHub workspace
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div
                role="alert"
                className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 flex gap-3 text-red-300 text-xs sm:text-sm animate-in fade-in duration-200"
              >
                <AlertCircle className="h-5 w-5 shrink-0 text-red-400" />
                <p className="leading-snug">{error}</p>
              </div>
            )}

            <div className="space-y-1.5">
              <label
                className="text-xs font-semibold text-slate-300"
                htmlFor="email"
              >
                Work Email
              </label>
              <input
                id="email"
                type="email"
                className="field"
                placeholder="name@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                disabled={loading}
                autoComplete="email"
                autoFocus
              />
            </div>

            <div className="space-y-1.5">
              <div className="flex justify-between items-center">
                <label
                  className="text-xs font-semibold text-slate-300"
                  htmlFor="password"
                >
                  Password
                </label>
              </div>
              <div className="relative">
                <input
                  id="password"
                  type={showPassword ? "text" : "password"}
                  className="field pr-10"
                  placeholder="••••••••••••"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  disabled={loading}
                  autoComplete="current-password"
                />
                <button
                  type="button"
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-200 transition-colors p-1"
                  onClick={() => setShowPassword(!showPassword)}
                  tabIndex={-1}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? (
                    <EyeOff className="h-4 w-4" />
                  ) : (
                    <Eye className="h-4 w-4" />
                  )}
                </button>
              </div>
            </div>

            <button
              type="submit"
              className="primary-button w-full !py-3 mt-4 flex items-center justify-center font-bold text-sm shadow-xl shadow-cyan-500/15"
              disabled={loading}
            >
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin mr-2" />
                  Signing in...
                </>
              ) : (
                "Sign in"
              )}
            </button>
          </form>

          <div className="mt-8 pt-6 border-t border-slate-800 text-center">
            <p className="text-xs text-slate-400">
              Don&apos;t have an account?{" "}
              <Link
                href="/register"
                className="text-cyan-400 hover:text-cyan-300 font-semibold transition-colors"
              >
                Create account
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}