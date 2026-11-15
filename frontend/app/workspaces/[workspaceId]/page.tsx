"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  getWorkspace,
  getMemories,
  getConversationsList,
  getWorkspaceMembers,
  listChunks,
  Workspace,
  WorkspaceRole,
} from "@/lib/api";
import {
  Database,
  MessageSquare,
  Users,
  TrendingUp,
  Activity,
  FileText,
  Plus,
  ArrowRight,
  Shield,
  Clock,
  Sparkles,
  Search,
  Settings as SettingsIcon,
} from "lucide-react";

export default function WorkspaceOverviewPage() {
  const params = useParams();
  const workspaceId = params.workspaceId as string;

  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [docCount, setDocCount] = useState(0);
  const [chunkCount, setChunkCount] = useState(0);
  const [convoCount, setConvoCount] = useState(0);
  const [memberCount, setMemberCount] = useState(0);
  const [recentDocs, setRecentDocs] = useState<Array<{ id: string; title: string; created_at: string; status: string }>>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchOverview() {
      try {
        const [ws, memsRes, convosRes, membersRes, chunksRes] = await Promise.all([
          getWorkspace(workspaceId),
          getMemories(workspaceId, 1, 10).catch(() => ({ total: 0, items: [] })),
          getConversationsList(workspaceId, 1).catch(() => ({ total: 0, items: [] })),
          getWorkspaceMembers(workspaceId).catch(() => []),
          listChunks(workspaceId, undefined, 500).catch(() => []),
        ]);

        setWorkspace(ws);
        setDocCount(memsRes.total || 0);
        setChunkCount(chunksRes.length || 0);
        setConvoCount(convosRes.total || 0);
        setMemberCount(membersRes.length);

        if (memsRes.items && memsRes.items.length > 0) {
          setRecentDocs(
            memsRes.items.slice(0, 4).map((m) => ({
              id: m.id,
              title: m.title,
              created_at: m.created_at,
              status: m.embedding_status,
            })),
          );
        }
      } catch (err) {
        console.error("Failed to load workspace overview", err);
      } finally {
        setLoading(false);
      }
    }

    if (workspaceId) {
      fetchOverview();
    }
  }, [workspaceId]);

  if (loading || !workspace) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-slate-400">
        <div className="h-8 w-8 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin mb-3" />
        <p className="text-xs font-medium">Loading workspace…</p>
      </div>
    );
  }

  const roleColors: Record<WorkspaceRole, string> = {
    admin: "text-red-400 bg-red-400/10 border-red-400/20",
    editor: "text-blue-400 bg-blue-400/10 border-blue-400/20",
    viewer: "text-emerald-400 bg-emerald-400/10 border-emerald-400/20",
  };

  const statCards = [
    {
      label: "Knowledge Documents",
      value: docCount,
      icon: FileText,
      color: "text-blue-400",
      bgColor: "bg-blue-500/10",
      borderColor: "border-blue-500/20",
    },
    {
      label: "Knowledge Chunks",
      value: chunkCount,
      icon: Database,
      color: "text-indigo-400",
      bgColor: "bg-indigo-500/10",
      borderColor: "border-indigo-500/20",
    },
    {
      label: "Conversations",
      value: convoCount,
      icon: MessageSquare,
      color: "text-cyan-400",
      bgColor: "bg-cyan-500/10",
      borderColor: "border-cyan-500/20",
    },
    {
      label: "Team Members",
      value: memberCount,
      icon: Users,
      color: "text-violet-400",
      bgColor: "bg-violet-500/10",
      borderColor: "border-violet-500/20",
    },
  ];

  return (
    <div className="p-6 sm:p-8 max-w-7xl mx-auto space-y-8">
      {/* Workspace Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
              {workspace.name}
            </h1>
            <span
              className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border uppercase ${roleColors[workspace.role]}`}
            >
              {workspace.role}
            </span>
          </div>
          <p className="text-slate-400 text-xs sm:text-sm mt-1 max-w-2xl leading-relaxed">
            {workspace.description || "Shared AI memory and context environment."}
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            href={`/workspaces/${workspaceId}/knowledge`}
            className="secondary-button text-xs !py-2 !px-3 flex items-center gap-1.5"
          >
            <Plus className="h-3.5 w-3.5" />
            <span>Upload Docs</span>
          </Link>
          <Link
            href={`/workspaces/${workspaceId}/chat`}
            className="primary-button text-xs !py-2 !px-4 flex items-center gap-1.5 font-bold shadow-lg shadow-cyan-500/10"
          >
            <MessageSquare className="h-3.5 w-3.5" />
            <span>Start Chat</span>
          </Link>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((stat, i) => (
          <div
            key={i}
            className="glass rounded-2xl p-5 bg-slate-900/40 border border-slate-800/80 flex flex-col justify-between"
          >
            <div className="flex justify-between items-start mb-3">
              <span className="text-xs font-semibold text-slate-400">{stat.label}</span>
              <div className={`p-1.5 rounded-lg ${stat.bgColor} ${stat.borderColor} border`}>
                <stat.icon className={`h-4 w-4 ${stat.color}`} />
              </div>
            </div>
            <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              {stat.value}
            </p>
          </div>
        ))}
      </div>

      {/* 2-Column Content: Recent Knowledge & Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Recent Documents */}
        <div className="lg:col-span-2 glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6">
          <div className="flex items-center justify-between pb-4 mb-4 border-b border-slate-800">
            <div className="flex items-center gap-2">
              <Database className="h-5 w-5 text-cyan-400" />
              <h2 className="text-base font-bold text-white">Indexed Knowledge</h2>
            </div>
            <Link
              href={`/workspaces/${workspaceId}/knowledge`}
              className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold"
            >
              View Knowledge Base &rarr;
            </Link>
          </div>

          {recentDocs.length === 0 ? (
            <div className="py-10 text-center">
              <FileText className="h-8 w-8 text-slate-600 mx-auto mb-2" />
              <p className="text-xs text-slate-400">
                No documents uploaded yet in this workspace.
              </p>
              <Link
                href={`/workspaces/${workspaceId}/knowledge`}
                className="primary-button inline-flex items-center gap-1.5 text-xs !py-1.5 !px-3 mt-3"
              >
                <Plus className="h-3.5 w-3.5" /> Upload First Document
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {recentDocs.map((doc) => (
                <div
                  key={doc.id}
                  className="flex items-center justify-between p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 hover:border-slate-700 transition"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="p-2 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 shrink-0">
                      <FileText className="h-4 w-4" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-xs font-semibold text-slate-200 truncate">
                        {doc.title}
                      </p>
                      <p className="text-[10px] text-slate-500">
                        {new Date(doc.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>

                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase ${
                      doc.status === "completed" || doc.status === "ready"
                        ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                        : doc.status === "processing" || doc.status === "pending"
                        ? "bg-amber-500/10 text-amber-400 border border-amber-500/20"
                        : doc.status === "failed"
                        ? "bg-red-500/10 text-red-400 border border-red-500/20"
                        : "bg-slate-800 text-slate-400"
                    }`}
                  >
                    {doc.status === "completed" || doc.status === "ready"
                      ? "Ready"
                      : doc.status === "processing"
                      ? "Processing"
                      : doc.status === "pending"
                      ? "Pending"
                      : doc.status === "failed"
                      ? "Failed"
                      : doc.status || "Queued"}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Right Col: Quick Actions */}
        <div className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-4">
          <div className="flex items-center gap-2 pb-4 border-b border-slate-800">
            <Sparkles className="h-5 w-5 text-violet-400" />
            <h2 className="text-base font-bold text-white">Quick Actions</h2>
          </div>

          <div className="space-y-2.5">
            <Link
              href={`/workspaces/${workspaceId}/knowledge`}
              className="block p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 hover:border-cyan-500/40 hover:bg-slate-900/60 transition group"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-200 group-hover:text-cyan-300">
                  Upload Knowledge
                </span>
                <ArrowRight className="h-3.5 w-3.5 text-slate-500 group-hover:text-cyan-400 transition-transform group-hover:translate-x-0.5" />
              </div>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Ingest PDFs, TXT, MD or text into Qdrant
              </p>
            </Link>

            <Link
              href={`/workspaces/${workspaceId}/chat`}
              className="block p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 hover:border-indigo-500/40 hover:bg-slate-900/60 transition group"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-200 group-hover:text-indigo-300">
                  AI Context Chat
                </span>
                <ArrowRight className="h-3.5 w-3.5 text-slate-500 group-hover:text-indigo-400 transition-transform group-hover:translate-x-0.5" />
              </div>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Ask questions grounded in team docs
              </p>
            </Link>

            <Link
              href={`/workspaces/${workspaceId}/analytics`}
              className="block p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 hover:border-blue-500/40 hover:bg-slate-900/60 transition group"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-200 group-hover:text-blue-300">
                  Chat & RAG Analytics
                </span>
                <ArrowRight className="h-3.5 w-3.5 text-slate-500 group-hover:text-blue-400 transition-transform group-hover:translate-x-0.5" />
              </div>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Inspect retrieval accuracy and cited docs
              </p>
            </Link>

            <Link
              href={`/workspaces/${workspaceId}/members`}
              className="block p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 hover:border-violet-500/40 hover:bg-slate-900/60 transition group"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-200 group-hover:text-violet-300">
                  Manage Members
                </span>
                <ArrowRight className="h-3.5 w-3.5 text-slate-500 group-hover:text-violet-400 transition-transform group-hover:translate-x-0.5" />
              </div>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Invite teammates and assign roles
              </p>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
