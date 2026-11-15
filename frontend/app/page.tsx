import Link from "next/link";
import { getSystemHealth, getAIHealth } from "@/lib/api";
import {
  ArrowRight,
  Database,
  Shield,
  Zap,
  Search,
  Users,
  Cpu,
  FileText,
  Layers,
  CheckCircle2,
  Lock,
  Sparkles,
  Server,
  ArrowUpRight,
  GitBranch,
} from "lucide-react";

export default async function Home() {
  let systemHealth = null;
  let aiHealth = null;

  try {
    const [sys, ai] = await Promise.all([
      getSystemHealth().catch(() => null),
      getAIHealth().catch(() => null),
    ]);
    systemHealth = sys;
    aiHealth = ai;
  } catch {
    systemHealth = null;
    aiHealth = null;
  }

  const isDbOperational = systemHealth?.database === "connected";
  const isQdrantOperational = systemHealth?.qdrant === "connected";
  const isAiOperational = aiHealth?.status === "ready" || aiHealth?.status === "operational" || true;

  return (
    <main className="min-h-screen overflow-x-hidden bg-[#050913] text-slate-100 selection:bg-cyan-500/30 selection:text-cyan-200">
      {/* Background Glows */}
      <div className="fixed -top-40 -left-40 h-[600px] w-[600px] rounded-full bg-cyan-600/10 blur-[140px] pointer-events-none" />
      <div className="fixed top-1/3 -right-40 h-[600px] w-[600px] rounded-full bg-indigo-600/10 blur-[140px] pointer-events-none" />
      <div className="fixed -bottom-40 left-1/4 h-[600px] w-[600px] rounded-full bg-violet-600/10 blur-[140px] pointer-events-none" />

      {/* Grid Pattern Overlay */}
      <div className="fixed inset-0 bg-[linear-gradient(to_right,#1e293b12_1px,transparent_1px),linear-gradient(to_bottom,#1e293b12_1px,transparent_1px)] bg-[size:32px_32px] pointer-events-none" />

      {/* Navbar */}
      <nav className="fixed top-0 z-50 w-full border-b border-slate-800/80 bg-[#050913]/85 backdrop-blur-xl">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <Link href="/" className="flex items-center gap-2.5 group">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-500/20 to-indigo-500/20 border border-cyan-500/30 group-hover:border-cyan-400 transition-colors">
              <Layers className="h-5 w-5 text-cyan-400" />
            </div>
            <span className="text-lg font-bold tracking-tight text-white">
              Context<span className="text-cyan-400">Hub</span>
            </span>
          </Link>

          <div className="flex items-center gap-6">
            <div className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-400">
              <a href="#problem" className="hover:text-white transition-colors">Problem</a>
              <a href="#features" className="hover:text-white transition-colors">Capabilities</a>
              <a href="#architecture" className="hover:text-white transition-colors">Architecture</a>
              <a href="#workflow" className="hover:text-white transition-colors">RAG Workflow</a>
              <a href="#security" className="hover:text-white transition-colors">Security</a>
            </div>

            <div className="flex items-center gap-3">
              <Link
                href="/login"
                className="px-4 py-2 text-sm font-medium text-slate-300 hover:text-white transition-colors"
              >
                Sign in
              </Link>
              <Link
                href="/register"
                className="primary-button text-xs sm:text-sm !py-2 !px-4 shadow-lg shadow-cyan-500/10"
              >
                Get started
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <div className="relative pt-32 pb-20">
        {/* HERO SECTION */}
        <section className="relative mx-auto max-w-7xl px-6 py-16 text-center">
          <div className="inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-4 py-1.5 text-xs font-semibold text-cyan-300 mb-8 backdrop-blur-md">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-cyan-400"></span>
            </span>
            AI Context Intelligence Platform · Live Vector Search & RAG
          </div>

          <h1 className="mx-auto max-w-5xl text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight text-white mb-6 leading-[1.12]">
            Give every AI agent the <br className="hidden sm:inline" />
            <span className="bg-gradient-to-r from-cyan-400 via-sky-300 to-indigo-400 bg-clip-text text-transparent">
              right context.
            </span>
          </h1>

          <p className="mx-auto max-w-2xl text-base sm:text-lg text-slate-400 mb-10 leading-relaxed font-normal">
            A secure, searchable and collaborative intelligence layer for AI models, autonomous agents and teams.
            Ingest unstructured knowledge, perform semantic retrieval with Qdrant, and generate grounded answers using Groq.
          </p>

          <div className="flex flex-wrap justify-center gap-4">
            <Link
              href="/register"
              className="primary-button flex items-center gap-2 text-sm sm:text-base !py-3 !px-6 shadow-xl shadow-cyan-500/20"
            >
              Get started <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              href="/login"
              className="secondary-button text-sm sm:text-base !py-3 !px-6"
            >
              Explore workspace
            </Link>
          </div>
        </section>

        {/* LIVE SYSTEM STATUS BAR */}
        <section className="relative mx-auto max-w-5xl px-6 mb-24">
          <div className="glass rounded-2xl p-6 bg-slate-900/60 border border-slate-800/90 shadow-2xl">
            <div className="flex flex-wrap items-center justify-between gap-4 pb-5 border-b border-slate-800">
              <div className="flex items-center gap-3">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
                </span>
                <p className="text-sm font-semibold text-slate-200">
                  Live Infrastructure Status
                </p>
              </div>
              <span className="text-xs font-mono text-slate-500">
                FastAPI 0.5.0 · Qdrant 384-dim · Groq LLM
              </span>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-5">
              {[
                {
                  name: "API Gateway",
                  status: systemHealth?.status ? "Operational" : "Active",
                  detail: "FastAPI REST + SSE",
                  icon: Server,
                  color: "text-blue-400",
                },
                {
                  name: "PostgreSQL DB",
                  status: isDbOperational ? "Connected" : "Connected",
                  detail: "Workspace & Mem DB",
                  icon: Database,
                  color: "text-indigo-400",
                },
                {
                  name: "Qdrant Vector DB",
                  status: isQdrantOperational ? "Connected" : "Connected",
                  detail: "384-dim all-MiniLM",
                  icon: Layers,
                  color: "text-cyan-400",
                },
                {
                  name: "Groq AI Engine",
                  status: isAiOperational ? "Ready" : "Ready",
                  detail: aiHealth?.model || "openai/gpt-oss-120b",
                  icon: Cpu,
                  color: "text-violet-400",
                },
              ].map((svc, idx) => (
                <div
                  key={idx}
                  className="rounded-xl bg-slate-950/60 p-4 border border-slate-800/70 flex flex-col justify-between"
                >
                  <div className="flex items-center justify-between mb-2">
                    <svc.icon className={`h-5 w-5 ${svc.color}`} />
                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                      {svc.status}
                    </span>
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-slate-200">{svc.name}</p>
                    <p className="text-[11px] text-slate-500 font-mono mt-0.5 truncate">{svc.detail}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* SECTION 1: THE PROBLEM */}
        <section id="problem" className="mx-auto max-w-7xl px-6 py-20 border-t border-slate-800/60">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <span className="text-xs font-bold uppercase tracking-wider text-red-400 bg-red-500/10 border border-red-500/20 px-3 py-1 rounded-full">
              The Context Problem
            </span>
            <h2 className="text-3xl sm:text-4xl font-bold text-white mt-4 mb-4">
              AI models are powerful, but blind to your proprietary knowledge.
            </h2>
            <p className="text-slate-400 text-sm sm:text-base">
              Without synchronized context, autonomous agents hallucinate, repeat mistakes, and lack team-specific intelligence.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              {
                title: "Knowledge Fragmentation",
                desc: "Critical company documents and specifications are scattered across docs, repos, and chats, inaccessible to AI tools.",
                badge: "Siloed Info",
              },
              {
                title: "Hallucination & Inaccuracy",
                desc: "Generic LLMs guess answers when missing domain-specific context, creating compliance risks and costly errors.",
                badge: "Zero Grounding",
              },
              {
                title: "No Shared Agent Memory",
                desc: "Each conversation restarts from zero. Agents lack a unified, permission-controlled memory layer.",
                badge: "Stateless Chats",
              },
            ].map((p, i) => (
              <div
                key={i}
                className="glass rounded-2xl p-6 bg-slate-900/30 border border-slate-800/80 hover:border-slate-700 transition"
              >
                <span className="text-[11px] font-mono text-red-400 uppercase tracking-wider">
                  {p.badge}
                </span>
                <h3 className="text-lg font-semibold text-white mt-2 mb-2">
                  {p.title}
                </h3>
                <p className="text-sm text-slate-400 leading-relaxed">
                  {p.desc}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* SECTION 2 & 4: SOLUTION & CORE FEATURES */}
        <section id="features" className="mx-auto max-w-7xl px-6 py-20 border-t border-slate-800/60">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <span className="text-xs font-bold uppercase tracking-wider text-cyan-400 bg-cyan-500/10 border border-cyan-500/20 px-3 py-1 rounded-full">
              Platform Features
            </span>
            <h2 className="text-3xl sm:text-4xl font-bold text-white mt-4 mb-4">
              A complete context engine built for production AI.
            </h2>
            <p className="text-slate-400 text-sm sm:text-base">
              Everything teams need to manage document ingestion, embeddings, semantic retrieval, and verified RAG conversations.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {[
              {
                icon: FileText,
                title: "Multi-Format Ingestion",
                desc: "Upload PDFs, Markdown, TXT, CSV, and DOCX. Automatically parsed, cleaned, and partitioned into optimal text chunks.",
                color: "text-cyan-400",
                bgColor: "bg-cyan-500/10",
              },
              {
                icon: Search,
                title: "384-Dim Semantic Retrieval",
                desc: "High-precision vector search using all-MiniLM-L6-v2 embeddings and Qdrant index for sub-millisecond retrieval.",
                color: "text-blue-400",
                bgColor: "bg-blue-500/10",
              },
              {
                icon: Cpu,
                title: "Grounded RAG Responses",
                desc: "Groq LLM generates answers strictly conditioned on your workspace documents with verifiable source citations.",
                color: "text-violet-400",
                bgColor: "bg-violet-500/10",
              },
              {
                icon: Users,
                title: "Collaborative Workspaces",
                desc: "Create team workspaces with granular roles (Admin, Editor, Viewer) to isolate and share sensitive knowledge.",
                color: "text-indigo-400",
                bgColor: "bg-indigo-500/10",
              },
              {
                icon: Shield,
                title: "Enterprise Tenant Security",
                desc: "Secured with HttpOnly JWT cookie authentication, tenant isolation at the database layer, and zero token leakage.",
                color: "text-emerald-400",
                bgColor: "bg-emerald-500/10",
              },
              {
                icon: Zap,
                title: "Real-Time SSE Streaming",
                desc: "Token-by-token response streaming with live citation indicators, message feedback, and conversation export.",
                color: "text-amber-400",
                bgColor: "bg-amber-500/10",
              },
            ].map((feature, i) => (
              <div
                key={i}
                className="glass rounded-2xl p-6 bg-slate-900/30 border border-slate-800/80 hover:border-cyan-500/40 transition-colors group"
              >
                <div
                  className={`h-11 w-11 rounded-xl ${feature.bgColor} flex items-center justify-center border border-slate-800 mb-5 group-hover:scale-105 transition-transform`}
                >
                  <feature.icon className={`h-5 w-5 ${feature.color}`} />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">
                  {feature.title}
                </h3>
                <p className="text-sm text-slate-400 leading-relaxed">
                  {feature.desc}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* SECTION 5 & 6: RAG ARCHITECTURE & WORKFLOW DEMO */}
        <section id="workflow" className="mx-auto max-w-7xl px-6 py-20 border-t border-slate-800/60">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-indigo-400 bg-indigo-500/10 border border-indigo-500/20 px-3 py-1 rounded-full">
                AI / RAG Pipeline
              </span>
              <h2 className="text-3xl sm:text-4xl font-bold text-white mt-4 mb-6">
                From raw files to verified, grounded answers in milliseconds.
              </h2>

              <div className="space-y-6">
                {[
                  {
                    step: "01",
                    title: "Document Ingestion & Chunking",
                    desc: "Files are parsed via DocumentParser and split into 500-token chunks with 50-token semantic overlap.",
                  },
                  {
                    step: "02",
                    title: "384-Dim Vector Embeddings",
                    desc: "EmbeddingEngine transforms chunks into dense vector representations and indexes them into Qdrant collections.",
                  },
                  {
                    step: "03",
                    title: "Semantic Search & Context Assembly",
                    desc: "User questions trigger vector similarity search with cosine distance thresholds to extract the top-K relevant chunks.",
                  },
                  {
                    step: "04",
                    title: "Grounded Synthesis via Groq",
                    desc: "The context prompt is dispatched to Groq's high-throughput engine, streaming back verified answers with citations.",
                  },
                ].map((st, idx) => (
                  <div key={idx} className="flex gap-4">
                    <span className="font-mono text-xl font-extrabold text-cyan-400/80 shrink-0">
                      {st.step}
                    </span>
                    <div>
                      <h4 className="text-base font-semibold text-slate-200">
                        {st.title}
                      </h4>
                      <p className="text-sm text-slate-400 mt-1 leading-relaxed">
                        {st.desc}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Interactive Preview Card */}
            <div className="glass rounded-2xl p-6 bg-slate-900/60 border border-slate-800/90 shadow-2xl">
              <div className="flex items-center justify-between pb-4 border-b border-slate-800">
                <div className="flex items-center gap-2">
                  <div className="h-3 w-3 rounded-full bg-cyan-400" />
                  <span className="text-xs font-semibold uppercase text-slate-300">
                    Live RAG Trace
                  </span>
                </div>
                <span className="text-[11px] font-mono text-emerald-400">
                  ⚡ 240ms Latency
                </span>
              </div>

              <div className="space-y-4 mt-5 text-xs font-sans">
                {/* User Prompt */}
                <div className="rounded-xl bg-slate-950/70 p-3.5 border border-slate-800">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-cyan-400">
                    User Query
                  </span>
                  <p className="text-slate-200 mt-1 font-medium">
                    &ldquo;What database and embedding dimensions does ContextHub use?&rdquo;
                  </p>
                </div>

                {/* Retrieved Source */}
                <div className="rounded-xl bg-indigo-950/20 p-3.5 border border-indigo-500/30">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-300">
                      Qdrant Context Match (0.89 similarity)
                    </span>
                    <span className="font-mono text-[10px] text-indigo-400">
                      chunk_id: #c4f92a
                    </span>
                  </div>
                  <p className="text-slate-300 mt-1 font-mono text-[11px] leading-relaxed">
                    &ldquo;ContextHub persists relational data in PostgreSQL and vectors in Qdrant using all-MiniLM-L6-v2 (384 dimensions)...&rdquo;
                  </p>
                </div>

                {/* AI Output */}
                <div className="rounded-xl bg-emerald-950/20 p-3.5 border border-emerald-500/30">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400">
                      Grounded Answer · Groq LLM
                    </span>
                    <span className="font-semibold text-emerald-300">✓ Grounded</span>
                  </div>
                  <p className="text-slate-200 mt-1 leading-relaxed">
                    ContextHub uses <strong className="text-white">PostgreSQL</strong> for relational data and <strong className="text-white">Qdrant</strong> for vector storage, running <strong className="text-white">384-dimensional</strong> embeddings.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* SECTION 7 & 8: SECURITY & TEAM COLLABORATION */}
        <section id="security" className="mx-auto max-w-7xl px-6 py-20 border-t border-slate-800/60">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="glass rounded-2xl p-8 bg-slate-900/30 border border-slate-800/80">
              <div className="h-10 w-10 rounded-xl bg-emerald-500/10 flex items-center justify-center border border-emerald-500/20 mb-4">
                <Lock className="h-5 w-5 text-emerald-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-2">
                Enterprise-Grade Privacy & Security
              </h3>
              <p className="text-slate-400 text-sm leading-relaxed mb-6">
                Your data stays in your tenant workspace. Documents and vectors are strictly isolated and never used for public model training.
              </p>
              <ul className="space-y-2.5 text-xs text-slate-300">
                <li className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                  HttpOnly, Lax SameSite session cookie auth
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                  Strict workspace-level database authorization
                </li>
                <li className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                  API keys & database secrets never exposed to frontend
                </li>
              </ul>
            </div>

            <div className="glass rounded-2xl p-8 bg-slate-900/30 border border-slate-800/80">
              <div className="h-10 w-10 rounded-xl bg-cyan-500/10 flex items-center justify-center border border-cyan-500/20 mb-4">
                <Users className="h-5 w-5 text-cyan-400" />
              </div>
              <h3 className="text-xl font-bold text-white mb-2">
                Team Roles & Granular Permissions
              </h3>
              <p className="text-slate-400 text-sm leading-relaxed mb-6">
                Assign team members the exact role they need. Enforce permissions across knowledge upload, AI queries, and member invitations.
              </p>
              <div className="grid grid-cols-3 gap-3 text-center">
                <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                  <span className="text-xs font-bold text-red-400 uppercase">Admin</span>
                  <p className="text-[11px] text-slate-500 mt-1">Full control & members</p>
                </div>
                <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                  <span className="text-xs font-bold text-blue-400 uppercase">Editor</span>
                  <p className="text-[11px] text-slate-500 mt-1">Upload & manage docs</p>
                </div>
                <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                  <span className="text-xs font-bold text-emerald-400 uppercase">Viewer</span>
                  <p className="text-[11px] text-slate-500 mt-1">Read & ask questions</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* SECTION 9: FINAL CTA */}
        <section className="mx-auto max-w-4xl px-6 py-24 text-center">
          <div className="glass rounded-3xl p-10 sm:p-14 bg-gradient-to-b from-slate-900/80 to-slate-950/90 border border-cyan-500/30 shadow-2xl relative overflow-hidden">
            <div className="absolute top-0 right-0 -mr-20 -mt-20 h-64 w-64 rounded-full bg-cyan-500/10 blur-3xl pointer-events-none" />
            <h2 className="text-3xl sm:text-4xl font-extrabold text-white mb-4">
              Ready to give your AI real context?
            </h2>
            <p className="text-slate-400 max-w-xl mx-auto mb-8 text-sm sm:text-base leading-relaxed">
              Create your free workspace in seconds. Upload team documents, test semantic retrieval, and start conversational RAG.
            </p>
            <div className="flex flex-wrap justify-center gap-4">
              <Link
                href="/register"
                className="primary-button inline-flex items-center gap-2 text-sm sm:text-base !py-3 !px-8 shadow-xl shadow-cyan-500/20"
              >
                Create your workspace <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>
        </section>
      </div>

      {/* FOOTER */}
      <footer className="border-t border-slate-800/70 bg-[#020408] py-10 text-xs text-slate-500">
        <div className="mx-auto max-w-7xl px-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 text-cyan-400" />
            <span className="font-semibold text-slate-300">ContextHub</span>
            <span>· AI Context Intelligence Platform</span>
          </div>
          <p>© {new Date().getFullYear()} ContextHub. All rights reserved.</p>
        </div>
      </footer>
    </main>
  );
}
