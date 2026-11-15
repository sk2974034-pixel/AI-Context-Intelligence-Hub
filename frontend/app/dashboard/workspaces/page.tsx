"use client";

import Link from "next/link";
import { FormEvent, useCallback, useEffect, useState } from "react";
import {
  addWorkspaceMember,
  createWorkspace,
  getWorkspaceMembers,
  getWorkspaces,
  Workspace,
  WorkspaceMember,
  WorkspaceRole,
} from "@/lib/api";
import {
  Layers,
  Plus,
  ArrowRight,
  Database,
  MessageSquare,
  Users,
  Settings as SettingsIcon,
  BarChart,
  Shield,
  Clock,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Mail,
} from "lucide-react";

export default function WorkspacesPage() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [selected, setSelected] = useState<Workspace | null>(null);
  const [members, setMembers] = useState<WorkspaceMember[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [isCreatingModalOpen, setIsCreatingModalOpen] = useState(false);
  const [isInviteModalOpen, setIsInviteModalOpen] = useState(false);

  const [newWorkspaceName, setNewWorkspaceName] = useState("");
  const [newWorkspaceDesc, setNewWorkspaceDesc] = useState("");

  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState<WorkspaceRole>("editor");

  const loadMembers = useCallback(async (workspace: Workspace) => {
    setSelected(workspace);
    setError("");
    try {
      const memberList = await getWorkspaceMembers(workspace.id);
      setMembers(memberList);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load members");
    }
  }, []);

  const loadWorkspaces = useCallback(async () => {
    try {
      const items = await getWorkspaces();
      setWorkspaces(items);
      if (items.length > 0) {
        if (!selected || !items.some((w) => w.id === selected.id)) {
          void loadMembers(items[0]);
        }
      } else {
        setSelected(null);
        setMembers([]);
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load workspaces");
    } finally {
      setLoading(false);
    }
  }, [loadMembers, selected]);

  useEffect(() => {
    loadWorkspaces();
  }, [loadWorkspaces]);

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!newWorkspaceName.trim()) return;

    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const ws = await createWorkspace({
        name: newWorkspaceName.trim(),
        description: newWorkspaceDesc.trim() || undefined,
      });
      setNewWorkspaceName("");
      setNewWorkspaceDesc("");
      setIsCreatingModalOpen(false);
      setSuccess(`Workspace "${ws.name}" created successfully.`);
      await loadWorkspaces();
      void loadMembers(ws);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to create workspace");
    } finally {
      setBusy(false);
    }
  }

  async function handleAddMember(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selected || !inviteEmail.trim()) return;

    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const member = await addWorkspaceMember(selected.id, {
        email: inviteEmail.trim().toLowerCase(),
        role: inviteRole,
      });
      setMembers((current) => [...current, member]);
      setInviteEmail("");
      setIsInviteModalOpen(false);
      setSuccess(`Member ${member.user.full_name} added successfully.`);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to add member");
    } finally {
      setBusy(false);
    }
  }

  const roleColors: Record<WorkspaceRole, string> = {
    admin: "text-red-400 bg-red-400/10 border-red-400/20",
    editor: "text-blue-400 bg-blue-400/10 border-blue-400/20",
    viewer: "text-emerald-400 bg-emerald-400/10 border-emerald-400/20",
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-800">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
            Workspaces
          </h1>
          <p className="text-slate-400 text-xs sm:text-sm mt-1">
            Create and organize isolated context environments for your projects and teams.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => void loadWorkspaces()}
            className="secondary-button text-xs !py-2 !px-3"
          >
            Refresh
          </button>
          <button
            onClick={() => setIsCreatingModalOpen(true)}
            className="primary-button inline-flex items-center gap-1.5 text-xs sm:text-sm !py-2 !px-4 shadow-lg shadow-cyan-500/10"
          >
            <Plus className="h-4 w-4" />
            <span>New Workspace</span>
          </button>
        </div>
      </div>

      {/* Notifications */}
      {error && (
        <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 flex gap-3 text-red-300 text-xs sm:text-sm">
          <AlertCircle className="h-5 w-5 shrink-0 text-red-400" />
          <p>{error}</p>
        </div>
      )}
      {success && (
        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex gap-3 text-emerald-300 text-xs sm:text-sm">
          <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-400" />
          <p>{success}</p>
        </div>
      )}

      {/* Main Split: Workspaces List & Selected Detail / Member management */}
      <div className="grid gap-6 xl:grid-cols-[minmax(0,1fr)_380px]">
        {/* Workspace Cards */}
        <section className="space-y-4">
          {loading ? (
            <div className="py-12 flex justify-center">
              <Loader2 className="h-6 w-6 text-cyan-400 animate-spin" />
            </div>
          ) : workspaces.length === 0 ? (
            <div className="glass rounded-2xl p-10 bg-slate-900/30 border border-slate-800 text-center">
              <Layers className="h-10 w-10 text-slate-600 mx-auto mb-3" />
              <h3 className="text-base font-semibold text-white">
                No Workspaces Yet
              </h3>
              <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
                Get started by creating your first workspace. You will be assigned as its Administrator.
              </p>
              <button
                onClick={() => setIsCreatingModalOpen(true)}
                className="primary-button inline-flex items-center gap-1.5 text-xs !py-2 !px-4 mt-4"
              >
                <Plus className="h-3.5 w-3.5" />
                <span>Create Workspace</span>
              </button>
            </div>
          ) : (
            workspaces.map((ws) => {
              const isSelected = selected?.id === ws.id;
              return (
                <div
                  key={ws.id}
                  onClick={() => void loadMembers(ws)}
                  className={`rounded-2xl border p-6 transition-colors cursor-pointer ${
                    isSelected
                      ? "border-cyan-500/50 bg-cyan-950/20 shadow-lg shadow-cyan-500/5"
                      : "border-slate-800/80 bg-slate-900/40 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2.5">
                        <h2 className="text-base font-bold text-white hover:text-cyan-300 transition-colors">
                          {ws.name}
                        </h2>
                        <span
                          className={`px-2.5 py-0.5 rounded-full text-[10px] font-semibold border capitalize ${roleColors[ws.role]}`}
                        >
                          {ws.role}
                        </span>
                      </div>
                      <p className="mt-1.5 text-xs text-slate-400 leading-relaxed">
                        {ws.description || "No description provided."}
                      </p>
                    </div>
                  </div>

                  {/* Actions Bar inside Card */}
                  <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800/80 pt-4 text-xs">
                    <span className="text-[11px] text-slate-500 flex items-center gap-1">
                      <Clock className="h-3.5 w-3.5" />
                      Created {new Date(ws.created_at).toLocaleDateString()}
                    </span>

                    <div className="flex items-center gap-2">
                      <Link
                        href={`/workspaces/${ws.id}/knowledge`}
                        onClick={(e) => e.stopPropagation()}
                        className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 hover:border-slate-700 hover:text-white transition-colors"
                      >
                        Knowledge
                      </Link>
                      <Link
                        href={`/workspaces/${ws.id}/chat`}
                        onClick={(e) => e.stopPropagation()}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-cyan-500/10 border border-cyan-500/30 px-3 py-1 font-semibold text-cyan-300 hover:bg-cyan-500/20 transition-colors"
                      >
                        <span>AI Chat</span>
                        <ArrowRight className="h-3.5 w-3.5" />
                      </Link>
                      <Link
                        href={`/workspaces/${ws.id}`}
                        onClick={(e) => e.stopPropagation()}
                        className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 hover:border-slate-700 hover:text-white transition-colors"
                      >
                        Enter Space
                      </Link>
                    </div>
                  </div>
                </div>
              );
            })
          )}
        </section>

        {/* Selected Workspace Panel */}
        <aside className="space-y-6">
          {selected ? (
            <div className="glass rounded-2xl bg-slate-900/40 border border-slate-800/80 p-6 space-y-6">
              <div className="flex items-start justify-between pb-4 border-b border-slate-800">
                <div>
                  <h3 className="font-bold text-sm text-white">{selected.name}</h3>
                  <p className="text-[11px] text-slate-500 capitalize mt-0.5">
                    Your role: {selected.role}
                  </p>
                </div>
                <Link
                  href={`/workspaces/${selected.id}/chat`}
                  className="primary-button text-xs !py-1.5 !px-3 font-semibold"
                >
                  Open Chat
                </Link>
              </div>

              {/* Workspace Navigation Links */}
              <div className="grid grid-cols-2 gap-2 text-xs">
                <Link
                  href={`/workspaces/${selected.id}/knowledge`}
                  className="p-2.5 rounded-xl bg-slate-950/60 border border-slate-800 hover:border-slate-700 text-slate-300 flex items-center gap-2"
                >
                  <Database className="h-3.5 w-3.5 text-cyan-400" />
                  <span>Knowledge</span>
                </Link>
                <Link
                  href={`/workspaces/${selected.id}/chat`}
                  className="p-2.5 rounded-xl bg-slate-950/60 border border-slate-800 hover:border-slate-700 text-slate-300 flex items-center gap-2"
                >
                  <MessageSquare className="h-3.5 w-3.5 text-indigo-400" />
                  <span>AI Chat</span>
                </Link>
                <Link
                  href={`/workspaces/${selected.id}/analytics`}
                  className="p-2.5 rounded-xl bg-slate-950/60 border border-slate-800 hover:border-slate-700 text-slate-300 flex items-center gap-2"
                >
                  <BarChart className="h-3.5 w-3.5 text-blue-400" />
                  <span>Analytics</span>
                </Link>
                <Link
                  href={`/workspaces/${selected.id}/settings`}
                  className="p-2.5 rounded-xl bg-slate-950/60 border border-slate-800 hover:border-slate-700 text-slate-300 flex items-center gap-2"
                >
                  <SettingsIcon className="h-3.5 w-3.5 text-slate-400" />
                  <span>Settings</span>
                </Link>
              </div>

              {/* Members List */}
              <div className="space-y-3 pt-2 border-t border-slate-800">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-300 flex items-center gap-1.5">
                    <Users className="h-4 w-4 text-violet-400" />
                    Team Members ({members.length})
                  </span>
                  {selected.role === "admin" && (
                    <button
                      type="button"
                      onClick={() => setIsInviteModalOpen(true)}
                      className="text-xs text-cyan-400 hover:text-cyan-300 font-semibold"
                    >
                      + Invite
                    </button>
                  )}
                </div>

                <div className="space-y-2 max-h-48 overflow-y-auto">
                  {members.map((m) => (
                    <div
                      key={m.id}
                      className="flex items-center justify-between p-2 rounded-xl bg-slate-950/40 border border-slate-800/60 text-xs"
                    >
                      <div className="min-w-0 pr-2">
                        <p className="font-semibold text-slate-200 truncate">
                          {m.user.full_name}
                        </p>
                        <p className="text-[10px] text-slate-500 truncate">
                          {m.user.email}
                        </p>
                      </div>
                      <span
                        className={`px-2 py-0.5 rounded-full text-[9px] font-semibold uppercase ${roleColors[m.role]}`}
                      >
                        {m.role}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="glass rounded-2xl bg-slate-900/40 border border-slate-800/80 p-6 text-center text-xs text-slate-500">
              Select a workspace to view details and team members.
            </div>
          )}
        </aside>
      </div>

      {/* CREATE WORKSPACE MODAL */}
      {isCreatingModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
          <div className="glass relative w-full max-w-md rounded-2xl border border-slate-700 bg-slate-900/95 p-6 shadow-2xl">
            <h3 className="text-lg font-bold text-white mb-1">
              Create New Workspace
            </h3>
            <p className="text-xs text-slate-400 mb-5">
              Set up an isolated context store for your team or AI agent workflow.
            </p>

            <form onSubmit={handleCreate} className="space-y-4">
              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-300">
                  Workspace Name
                </label>
                <input
                  type="text"
                  required
                  minLength={2}
                  maxLength={120}
                  className="field !text-sm"
                  placeholder="e.g., Engineering Intelligence Hub"
                  value={newWorkspaceName}
                  onChange={(e) => setNewWorkspaceName(e.target.value)}
                  disabled={busy}
                  autoFocus
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-300">
                  Description (Optional)
                </label>
                <textarea
                  className="field !text-xs min-h-[80px]"
                  placeholder="e.g., Architecture specs, design docs, and onboarding context."
                  value={newWorkspaceDesc}
                  onChange={(e) => setNewWorkspaceDesc(e.target.value)}
                  disabled={busy}
                  maxLength={500}
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3">
                <button
                  type="button"
                  onClick={() => setIsCreatingModalOpen(false)}
                  className="secondary-button text-xs !py-2 !px-4"
                  disabled={busy}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={busy || !newWorkspaceName.trim()}
                  className="primary-button text-xs !py-2 !px-4 font-bold"
                >
                  {busy ? "Creating…" : "Create Workspace"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* INVITE MEMBER MODAL */}
      {isInviteModalOpen && selected && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-sm">
          <div className="glass relative w-full max-w-md rounded-2xl border border-slate-700 bg-slate-900/95 p-6 shadow-2xl">
            <h3 className="text-lg font-bold text-white mb-1">
              Invite Team Member
            </h3>
            <p className="text-xs text-slate-400 mb-5">
              Add a registered colleague to &ldquo;{selected.name}&rdquo;.
            </p>

            <form onSubmit={handleAddMember} className="space-y-4">
              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-300">
                  Registered Email Address
                </label>
                <input
                  type="email"
                  required
                  className="field !text-sm"
                  placeholder="colleague@company.com"
                  value={inviteEmail}
                  onChange={(e) => setInviteEmail(e.target.value)}
                  disabled={busy}
                  autoFocus
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-300">
                  Assigned Role
                </label>
                <select
                  value={inviteRole}
                  onChange={(e) => setInviteRole(e.target.value as WorkspaceRole)}
                  className="field !text-xs bg-slate-900/90 cursor-pointer"
                  disabled={busy}
                >
                  <option value="viewer">Viewer (Read documents, ask AI questions)</option>
                  <option value="editor">Editor (Upload knowledge, create conversations)</option>
                  <option value="admin">Admin (Manage members, full configuration)</option>
                </select>
              </div>

              <div className="flex items-center justify-end gap-3 pt-3">
                <button
                  type="button"
                  onClick={() => setIsInviteModalOpen(false)}
                  className="secondary-button text-xs !py-2 !px-4"
                  disabled={busy}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={busy || !inviteEmail.trim()}
                  className="primary-button text-xs !py-2 !px-4 font-bold"
                >
                  {busy ? "Adding…" : "Add Member"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
