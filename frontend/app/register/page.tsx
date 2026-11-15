"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { register, login } from "@/lib/api";
import {
  Eye,
  EyeOff,
  Loader2,
  Layers,
  AlertCircle,
  ArrowLeft,
  CheckCircle2,
  Shield,
  Zap,
} from "lucide-react";

export default function RegisterPage() {
  const router = useRouter();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  // Password strength calculation
  const getPasswordStrength = (pwd: string) => {
    let score = 0;
    if (pwd.length >= 8) score += 1;
    if (/[A-Z]/.test(pwd)) score += 1;
    if (/[0-9]/.test(pwd)) score += 1;
    if (/[^A-Za-z0-9]/.test(pwd)) score += 1;
    return score;
  };

  const strengthScore = getPasswordStrength(password);

  const getStrengthColor = () => {
    if (strengthScore === 0) return "bg-slate-800";
    if (strengthScore === 1) return "bg-red-500";
    if (strengthScore === 2) return "bg-amber-500";
    if (strengthScore === 3) return "bg-blue-500";
    return "bg-emerald-500";
  };

  const getStrengthText = () => {
    if (password.length === 0) return "";
    if (strengthScore <= 1) return "Weak";
    if (strengthScore === 2) return "Fair";
    if (strengthScore === 3) return "Good";
    return "Strong";
  };

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");

    if (!fullName.trim()) {
      setError("Please enter your full name.");
      return;
    }

    if (!email.trim()) {
      setError("Please enter your work email.");
      return;
    }

    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match. Please verify.");
      return;
    }

    setLoading(true);

    try {
      await register({
        full_name: fullName.trim(),
        email: email.trim().toLowerCase(),
        password,
      });

      // Try automatic login
      try {
        await login({ email: email.trim().toLowerCase(), password });
        router.replace("/dashboard");
        router.refresh();
      } catch {
        setSuccess(true);
      }
    } catch (err) {
      if (err instanceof Error) {
        const msg = err.message.toLowerCase();
        if (msg.includes("already exists") || msg.includes("409")) {
          setError("An account with this email already exists. Please sign in instead.");
        } else if (msg.includes("422") || msg.includes("validation")) {
          setError("Please check your email and password format.");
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
      {/* Left Panel - Branding */}
      <div className="hidden lg:flex lg:w-1/2 relative bg-gradient-to-b from-[#070d1e] to-[#02050e] border-r border-slate-800/80 flex-col justify-between p-12 xl:p-16 overflow-hidden">
        {/* Glow Effects */}
        <div className="absolute bottom-[-20%] right-[-10%] w-[80%] h-[80%] rounded-full bg-violet-600/15 blur-[140px] pointer-events-none" />
        <div className="absolute top-[-20%] left-[-10%] w-[80%] h-[80%] rounded-full bg-cyan-600/15 blur-[140px] pointer-events-none" />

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
            Build and share <br />
            <span className="bg-gradient-to-r from-cyan-400 via-sky-300 to-indigo-400 bg-clip-text text-transparent">
              intelligent context.
            </span>
          </h1>

          <p className="text-slate-400 text-base xl:text-lg max-w-md leading-relaxed">
            Create collaborative workspaces, upload your team knowledge, and empower autonomous agents with accurate semantic search.
          </p>
        </div>

        {/* Testimonial / Value Box */}
        <div className="relative z-10 glass p-6 rounded-2xl max-w-lg border border-slate-800/90 bg-slate-900/60 shadow-2xl">
          <div className="flex gap-4">
            <div className="h-10 w-10 shrink-0 rounded-full bg-cyan-500/10 flex items-center justify-center border border-cyan-500/30 text-cyan-400 font-bold text-sm">
              CH
            </div>
            <div>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
                &ldquo;ContextHub gives our AI tools a dependable vector memory. Hallucinations dropped to zero once answers were grounded in our actual documentation.&rdquo;
              </p>
              <p className="text-[11px] text-slate-500 mt-2 font-mono">
                — Production AI Context Layer
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Right Panel - Register Form */}
      <div className="w-full lg:w-1/2 flex items-center justify-center p-6 sm:p-10 relative overflow-y-auto">
        <div className="absolute top-8 left-8">
          <Link
            href="/"
            className="inline-flex items-center gap-2 text-xs font-medium text-slate-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="h-4 w-4" /> Back to ContextHub
          </Link>
        </div>

        <div className="w-full max-w-md py-10">
          {success ? (
            <div className="glass p-8 rounded-2xl border border-emerald-500/30 bg-slate-900/80 text-center animate-in fade-in duration-300">
              <div className="mx-auto h-14 w-14 rounded-full bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center mb-5">
                <CheckCircle2 className="h-7 w-7 text-emerald-400" />
              </div>
              <h2 className="text-2xl font-bold text-white mb-2">Account Created</h2>
              <p className="text-slate-400 text-sm mb-6 leading-relaxed">
                Your ContextHub account has been registered successfully.
              </p>
              <Link
                href="/login"
                className="primary-button inline-flex items-center justify-center w-full !py-2.5 font-bold text-sm"
              >
                Sign in to your workspace
              </Link>
            </div>
          ) : (
            <>
              <div className="mb-8">
                <h2 className="text-2xl sm:text-3xl font-bold tracking-tight text-white mb-2">
                  Create your workspace account
                </h2>
                <p className="text-slate-400 text-sm">
                  Build and share intelligent context with your team.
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
                    htmlFor="fullName"
                  >
                    Full Name
                  </label>
                  <input
                    id="fullName"
                    type="text"
                    className="field"
                    placeholder="Jane Doe"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    required
                    disabled={loading}
                    autoComplete="name"
                    autoFocus
                  />
                </div>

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
                    placeholder="jane@company.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    disabled={loading}
                    autoComplete="email"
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
                    <span
                      className={`text-[11px] font-medium ${
                        strengthScore >= 3
                          ? "text-emerald-400"
                          : strengthScore === 2
                          ? "text-amber-400"
                          : "text-slate-500"
                      }`}
                    >
                      {getStrengthText()}
                    </span>
                  </div>
                  <div className="relative">
                    <input
                      id="password"
                      type={showPassword ? "text" : "password"}
                      className="field pr-10"
                      placeholder="At least 8 characters"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                      disabled={loading}
                      autoComplete="new-password"
                      minLength={8}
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

                  {/* Password Strength Meter */}
                  {password.length > 0 && (
                    <div className="flex gap-1.5 pt-1">
                      {[1, 2, 3, 4].map((level) => (
                        <div
                          key={level}
                          className={`h-1.5 flex-1 rounded-full transition-colors duration-200 ${
                            strengthScore >= level
                              ? getStrengthColor()
                              : "bg-slate-800"
                          }`}
                        />
                      ))}
                    </div>
                  )}
                </div>

                <div className="space-y-1.5">
                  <label
                    className="text-xs font-semibold text-slate-300"
                    htmlFor="confirmPassword"
                  >
                    Confirm Password
                  </label>
                  <div className="relative">
                    <input
                      id="confirmPassword"
                      type={showConfirmPassword ? "text" : "password"}
                      className="field pr-10"
                      placeholder="Re-type your password"
                      value={confirmPassword}
                      onChange={(e) => setConfirmPassword(e.target.value)}
                      required
                      disabled={loading}
                      autoComplete="new-password"
                      minLength={8}
                    />
                    <button
                      type="button"
                      className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-200 transition-colors p-1"
                      onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                      tabIndex={-1}
                      aria-label={
                        showConfirmPassword ? "Hide password" : "Show password"
                      }
                    >
                      {showConfirmPassword ? (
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
                      Creating account...
                    </>
                  ) : (
                    "Create account"
                  )}
                </button>
              </form>

              <div className="mt-8 pt-6 border-t border-slate-800 text-center">
                <p className="text-xs text-slate-400">
                  Already have an account?{" "}
                  <Link
                    href="/login"
                    className="text-cyan-400 hover:text-cyan-300 font-semibold transition-colors"
                  >
                    Sign in
                  </Link>
                </p>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
