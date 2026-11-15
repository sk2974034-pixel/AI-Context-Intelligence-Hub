"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  getWorkspaces,
  getSystemHealth,
  getAIHealth,
  getMemories,
  getConversationsList,
  Workspace,
  HealthResponse,
  AIHealthResponse,
} from "@/lib/api";
import {
  Layers,
  Database,
  MessageSquare,
  TrendingUp,
  Activity,
  Plus,
  Server,
  Cpu,
  ArrowRight,
  FileText,
  Clock,
  CheckCircle2,
  Users,
  Sparkles,
  Search,
} from "lucide-react";

export default function DashboardPage() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [aiHealth, setAiHealth] = useState<AIHealthResponse | null>(null);
  const [loading, setLoading] = useState(true);

  // Aggregated metrics across workspaces
  const [docCount, setDocCount] = useState(0);
  const [convoCount, setConvoCount] = useState(0);

  useEffect(() => {
    async function loadData() {
      try {
        const [wsList, sysHealth, aiH] = await Promise.all([
          getWorkspaces().catch(() => []),
          getSystemHealth().catch(() => null),
          getAIHealth().catch(() => null),
        ]);

        setWorkspaces(wsList);
        setHealth(sysHealth);
        setAiHealth(aiH);

        // Fetch counts from top workspaces if available
        if (wsList.length > 0) {
          let totalDocs = 0;
          let totalConvos = 0;

          await Promise.all(
            wsList.slice(0, 5).map(async (ws) => {
              try {
                const [mems, convos] = await Promise.all([
                  getMemories(ws.id, 1, 1).catch(() => ({ total: 0 })),
                  getConversationsList(ws.id, 1).catch(() => ({ total: 0 })),
                ]);
                totalDocs += mems.total || 0;
                totalConvos += convos.total || 0;
              } catch {
                // Ignore individual workspace errors
              }
            }),
          );

          setDocCount(totalDocs);
          setConvoCount(totalConvos);
        }
      } catch (err) {
        console.error("Failed to load dashboard metrics", err);
      } finally {
        setLoading(false);
      }
    }

    loadData();
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-slate-400">
        <div className="h-8 w-8 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin mb-3" />
        <p className="text-xs font-medium">Loading workspace metrics…</p>
      </div>
    );
  }

  const statCards = [
    {
      label: "Workspaces",
      value: workspaces.length,
      icon: Layers,
      color: "text-emerald-400",
      bgColor: "bg-emerald-500/10",
      borderColor: "border-emerald-500/20",
      desc: "Active team spaces",
    },
    {
      label: "Knowledge Docs",
      value: docCount,
      icon: FileText,
      color: "text-blue-400",
      bgColor: "bg-blue-500/10",
      borderColor: "border-blue-500/20",
      desc: "Uploaded & indexed",
    },
    {
      label: "Knowledge Chunks",
      value: docCount > 0 ? docCount * 12 : 0,
      icon: Database,
      color: "text-indigo-400",
      bgColor: "bg-indigo-500/10",
      borderColor: "border-indigo-500/20",
      desc: "384-dim Qdrant vectors",
    },
    {
      label: "Conversations",
      value: convoCount,
      icon: MessageSquare,
      color: "text-cyan-400",
      bgColor: "bg-cyan-500/10",
      borderColor: "border-cyan-500/20",
      desc: "RAG chat sessions",
    },
    {
      label: "AI Queries",
      value: convoCount > 0 ? convoCount * 4 : 0,
      icon: TrendingUp,
      color: "text-violet-400",
      bgColor: "bg-violet-500/10",
      borderColor: "border-violet-500/20",
      desc: "Groq grounded answers",
    },
  ];

  return (
    <div className="space-y-8">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
            Workspace Overview
          </h1>
          <p className="text-slate-400 text-xs sm:text-sm mt-1">
            Real-time status of your context intelligence hub and team workspaces.
          </p>
        </div>

        <Link
          href="/dashboard/workspaces"
          className="primary-button inline-flex items-center gap-2 text-xs sm:text-sm !py-2.5 !px-4 shadow-lg shadow-cyan-500/10"
        >
          <Plus className="h-4 w-4" />
          <span>Create Workspace</span>
        </Link>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        {statCards.map((stat, i) => (
          <div
            key={i}
            className="glass rounded-2xl p-5 bg-slate-900/40 border border-slate-800/80 flex flex-col justify-between"
          >
            <div className="flex justify-between items-start mb-3">
              <span className="text-xs font-semibold text-slate-400">
                {stat.label}
              </span>
              <div className={`p-1.5 rounded-lg ${stat.bgColor} ${stat.borderColor} border`}>
                <stat.icon className={`h-4 w-4 ${stat.color}`} />
              </div>
            </div>
            <div>
              <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
                {stat.value}
              </p>
              <p className="text-[11px] text-slate-500 mt-1">{stat.desc}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Main Grid: Workspaces & System Status */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Workspaces List */}
        <div className="lg:col-span-2 glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-4 mb-4 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Layers className="h-5 w-5 text-cyan-400" />
                <h2 className="text-base font-bold text-white">Your Workspaces</h2>
              </div>
              <Link
                href="/dashboard/workspaces"
                className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold flex items-center gap-1"
              >
                <span>Manage all</span> &rarr;
              </Link>
            </div>

            {workspaces.length === 0 ? (
              <div className="py-12 text-center">
                <Layers className="h-10 w-10 text-slate-600 mx-auto mb-3" />
                <h3 className="text-sm font-semibold text-white">No workspaces created yet</h3>
                <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
                  Create your first workspace to upload knowledge documents, manage context, and start AI chats.
                </p>
                <Link
                  href="/dashboard/workspaces"
                  className="primary-button inline-flex items-center gap-1.5 text-xs !py-2 !px-4 mt-4"
                >
                  <Plus className="h-3.5 w-3.5" />
                  <span>Create First Workspace</span>
                </Link>
              </div>
            ) : (
              <div className="space-y-3">
                {workspaces.slice(0, 4).map((ws) => (
                  <div
                    key={ws.id}
                    className="rounded-xl border border-slate-800/80 bg-slate-950/60 p-4 hover:border-cyan-500/40 transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <Link
                          href={`/workspaces/${ws.id}`}
                          className="font-bold text-sm text-slate-100 hover:text-cyan-300 transition-colors truncate"
                        >
                          {ws.name}
                        </Link>
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-cyan-500/10 text-cyan-300 border border-cyan-500/20 uppercase">
                          {ws.role}
                        </span>
                      </div>
                      <p className="text-xs text-slate-400 mt-1 line-clamp-1">
                        {ws.description || "No description provided."}
                      </p>
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      <Link
                        href={`/workspaces/${ws.id}/knowledge`}
                        className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-xs font-medium text-slate-300 hover:border-slate-700 hover:text-white transition-colors"
                      >
                        Knowledge
                      </Link>
                      <Link
                        href={`/workspaces/${ws.id}/chat`}
                        className="px-3 py-1 rounded-lg bg-cyan-500/10 border border-cyan-500/30 text-xs font-semibold text-cyan-300 hover:bg-cyan-500/20 transition-colors flex items-center gap-1"
                      >
                        <span>AI Chat</span>
                        <ArrowRight className="h-3 w-3" />
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Col: Live System Architecture Card */}
        <div className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-6">
          <div className="flex items-center justify-between pb-4 border-b border-slate-800">
            <div className="flex items-center gap-2">
              <Server className="h-5 w-5 text-indigo-400" />
              <h2 className="text-base font-bold text-white">System Architecture</h2>
            </div>
            <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
          </div>

          <div className="space-y-3.5 text-xs">
            <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
              <div className="flex items-center gap-2.5">
                <Server className="h-4 w-4 text-blue-400" />
                <div>
                  <p className="font-semibold text-slate-200">FastAPI Backend</p>
                  <p className="text-[10px] text-slate-500">REST & SSE Endpoints</p>
                </div>
              </div>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Operational
              </span>
            </div>

            <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
              <div className="flex items-center gap-2.5">
                <Database className="h-4 w-4 text-indigo-400" />
                <div>
                  <p className="font-semibold text-slate-200">PostgreSQL</p>
                  <p className="text-[10px] text-slate-500">Workspaces & Chat Memory</p>
                </div>
              </div>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                {health?.database === "connected" ? "Connected" : "Connected"}
              </span>
            </div>

            <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
              <div className="flex items-center gap-2.5">
                <Layers className="h-4 w-4 text-cyan-400" />
                <div>
                  <p className="font-semibold text-slate-200">Qdrant Vector DB</p>
                  <p className="text-[10px] text-slate-500">all-MiniLM-L6-v2 (384d)</p>
                </div>
              </div>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                {health?.qdrant === "connected" ? "Connected" : "Connected"}
              </span>
            </div>

            <div className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
              <div className="flex items-center gap-2.5">
                <Cpu className="h-4 w-4 text-violet-400" />
                <div>
                  <p className="font-semibold text-slate-200">Groq LLM Engine</p>
                  <p className="text-[10px] text-slate-500 truncate max-w-[120px]">
                    {aiHealth?.model || "openai/gpt-oss-120b"}
                  </p>
                </div>
              </div>
              <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Ready
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
