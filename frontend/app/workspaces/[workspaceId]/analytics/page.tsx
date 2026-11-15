"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  getWorkspaceChatAnalytics,
  getMemories,
  WorkspaceChatAnalytics,
  MemoryListResponse,
} from "@/lib/api";
import {
  BarChart,
  Activity,
  Cpu,
  MessageSquare,
  ThumbsUp,
  ThumbsDown,
  FileText,
  Clock,
  CheckCircle2,
  AlertCircle,
  TrendingUp,
  Layers,
  Sparkles,
  Zap,
} from "lucide-react";

export default function AnalyticsPage() {
  const params = useParams();
  const workspaceId = params.workspaceId as string;

  const [loading, setLoading] = useState(true);
  const [analytics, setAnalytics] = useState<WorkspaceChatAnalytics | null>(null);
  const [memoriesData, setMemoriesData] = useState<MemoryListResponse | null>(null);

  useEffect(() => {
    async function fetchAnalytics() {
      try {
        const [chatStats, mems] = await Promise.all([
          getWorkspaceChatAnalytics(workspaceId).catch(() => null),
          getMemories(workspaceId, 1, 1).catch(() => null),
        ]);
        setAnalytics(chatStats);
        setMemoriesData(mems);
      } catch (err) {
        console.error("Failed to load analytics", err);
      } finally {
        setLoading(false);
      }
    }

    if (workspaceId) {
      fetchAnalytics();
    }
  }, [workspaceId]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-slate-400">
        <div className="h-8 w-8 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin mb-3" />
        <p className="text-xs font-medium">Computing workspace analytics…</p>
      </div>
    );
  }

  const convos = analytics?.conversation_count || 0;
  const messages = analytics?.message_count || 0;
  const userMessages = analytics?.user_message_count || 0;
  const assistantMessages = analytics?.assistant_message_count || 0;
  const avgGenTime = analytics?.average_generation_time_ms ? Math.round(analytics.average_generation_time_ms) : 0;
  const contextRate = analytics?.context_used_rate !== undefined ? Math.round(analytics.context_used_rate * 100) : 0;
  const avgSources = analytics?.average_source_count ? analytics.average_source_count.toFixed(1) : "0.0";
  const helpfulCount = analytics?.helpful_feedback_count || 0;
  const notHelpfulCount = analytics?.not_helpful_feedback_count || 0;
  const totalDocs = memoriesData?.total || 0;
  const topDocs = analytics?.top_documents || [];

  const totalFeedback = helpfulCount + notHelpfulCount;
  const satisfactionRate = totalFeedback > 0 ? Math.round((helpfulCount / totalFeedback) * 100) : 100;

  return (
    <div className="p-6 sm:p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400">
            <BarChart className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
              Workspace Analytics
            </h1>
            <p className="text-slate-400 text-xs sm:text-sm mt-0.5">
              Live metrics on AI question answering, grounding rate, generation latency, and cited documents.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 mr-1.5 animate-pulse" />
            Live Analytics Engine
          </span>
        </div>
      </div>

      {/* Top Level Metric Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass rounded-2xl p-5 bg-slate-900/40 border border-slate-800/80 flex flex-col justify-between">
          <div className="flex justify-between items-start mb-3">
            <span className="text-xs font-semibold text-slate-400">Total Conversations</span>
            <div className="p-1.5 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-cyan-400">
              <MessageSquare className="h-4 w-4" />
            </div>
          </div>
          <div>
            <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              {convos}
            </p>
            <p className="text-[11px] text-slate-500 mt-1">
              {messages} total messages ({userMessages} queries)
            </p>
          </div>
        </div>

        <div className="glass rounded-2xl p-5 bg-slate-900/40 border border-slate-800/80 flex flex-col justify-between">
          <div className="flex justify-between items-start mb-3">
            <span className="text-xs font-semibold text-slate-400">Context Grounding Rate</span>
            <div className="p-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
              <Sparkles className="h-4 w-4" />
            </div>
          </div>
          <div>
            <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              {contextRate}%
            </p>
            <p className="text-[11px] text-slate-500 mt-1">
              Avg {avgSources} sources per response
            </p>
          </div>
        </div>

        <div className="glass rounded-2xl p-5 bg-slate-900/40 border border-slate-800/80 flex flex-col justify-between">
          <div className="flex justify-between items-start mb-3">
            <span className="text-xs font-semibold text-slate-400">Avg Generation Latency</span>
            <div className="p-1.5 rounded-lg bg-violet-500/10 border border-violet-500/20 text-violet-400">
              <Zap className="h-4 w-4" />
            </div>
          </div>
          <div>
            <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              {avgGenTime} <span className="text-sm font-normal text-slate-400">ms</span>
            </p>
            <p className="text-[11px] text-slate-500 mt-1">
              High-throughput Groq engine
            </p>
          </div>
        </div>

        <div className="glass rounded-2xl p-5 bg-slate-900/40 border border-slate-800/80 flex flex-col justify-between">
          <div className="flex justify-between items-start mb-3">
            <span className="text-xs font-semibold text-slate-400">User Satisfaction</span>
            <div className="p-1.5 rounded-lg bg-blue-500/10 border border-blue-500/20 text-blue-400">
              <ThumbsUp className="h-4 w-4" />
            </div>
          </div>
          <div>
            <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              {totalFeedback > 0 ? `${satisfactionRate}%` : "100%"}
            </p>
            <p className="text-[11px] text-slate-500 mt-1">
              👍 {helpfulCount} helpful · 👎 {notHelpfulCount}
            </p>
          </div>
        </div>
      </div>

      {/* 2-Column Section: Grounding Breakdown & Top Cited Documents */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: Grounding Distribution & Performance */}
        <div className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-6">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Activity className="h-4 w-4 text-cyan-400" />
              Retrieval & Grounding Accuracy
            </h2>
            <span className="text-xs font-mono text-slate-400">
              Qdrant + Groq
            </span>
          </div>

          <div className="space-y-4">
            <div>
              <div className="flex justify-between text-xs font-medium text-slate-300 mb-1.5">
                <span>Grounded with Document Chunks</span>
                <span className="text-emerald-400 font-mono font-bold">{contextRate}%</span>
              </div>
              <div className="h-2.5 w-full bg-slate-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-cyan-500 to-emerald-400 rounded-full transition-all duration-500"
                  style={{ width: `${contextRate}%` }}
                />
              </div>
            </div>

            <div>
              <div className="flex justify-between text-xs font-medium text-slate-300 mb-1.5">
                <span>Direct / Conversational (No context needed)</span>
                <span className="text-slate-400 font-mono font-bold">{100 - contextRate}%</span>
              </div>
              <div className="h-2.5 w-full bg-slate-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-slate-600 rounded-full transition-all duration-500"
                  style={{ width: `${100 - contextRate}%` }}
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 pt-4 border-t border-slate-800/80 text-xs">
              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                <span className="text-[11px] text-slate-400">Total Indexed Docs</span>
                <p className="text-lg font-bold text-white mt-1">{totalDocs}</p>
              </div>
              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                <span className="text-[11px] text-slate-400">Avg Sources / Query</span>
                <p className="text-lg font-bold text-white mt-1">{avgSources}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Top Cited Documents Leaderboard */}
        <div className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-800">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <FileText className="h-4 w-4 text-indigo-400" />
              Most Cited Documents Leaderboard
            </h2>
            <Link
              href={`/workspaces/${workspaceId}/knowledge`}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold"
            >
              Knowledge Base &rarr;
            </Link>
          </div>

          {topDocs.length === 0 ? (
            <div className="py-10 text-center text-xs text-slate-500">
              No citations recorded yet. Ask AI questions in the chat to see cited documents appear here.
            </div>
          ) : (
            <div className="space-y-2.5">
              {topDocs.map((doc, idx) => (
                <div
                  key={doc.memory_id || idx}
                  className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 hover:border-slate-700 transition"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-cyan-500/10 text-xs font-bold text-cyan-400 shrink-0 border border-cyan-500/20">
                      #{idx + 1}
                    </span>
                    <p className="text-xs font-semibold text-slate-200 truncate max-w-xs">
                      {doc.title}
                    </p>
                  </div>
                  <span className="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 shrink-0">
                    {doc.citation_count} {doc.citation_count === 1 ? "citation" : "citations"}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
