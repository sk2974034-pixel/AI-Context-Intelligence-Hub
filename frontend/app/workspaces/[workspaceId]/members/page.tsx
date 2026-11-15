"use client";

import { useEffect, useState, FormEvent } from "react";
import { useParams } from "next/navigation";
import {
  getWorkspace,
  getWorkspaceMembers,
  addWorkspaceMember,
  updateWorkspaceMemberRole,
  removeWorkspaceMember,
  getCurrentUser,
  Workspace,
  WorkspaceMember,
  WorkspaceRole,
  User,
} from "@/lib/api";
import {
  Users,
  Shield,
  UserPlus,
  Trash2,
  Mail,
  CheckCircle2,
  AlertCircle,
  Loader2,
  ShieldAlert,
  ShieldCheck,
  Eye,
  Edit3,
} from "lucide-react";

export default function MembersPage() {
  const params = useParams();
  const workspaceId = params.workspaceId as string;

  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [members, setMembers] = useState<WorkspaceMember[]>([]);
  const [loading, setLoading] = useState(true);

  const [email, setEmail] = useState("");
  const [role, setRole] = useState<WorkspaceRole>("editor");
  const [inviting, setInviting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const fetchMembersAndWorkspace = async () => {
    try {
      const [ws, mems, me] = await Promise.all([
        getWorkspace(workspaceId),
        getWorkspaceMembers(workspaceId),
        getCurrentUser(),
      ]);
      setWorkspace(ws);
      setMembers(mems);
      setCurrentUser(me);
    } catch (err) {
      console.error("Failed to load members", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (workspaceId) {
      fetchMembersAndWorkspace();
    }
  }, [workspaceId]);

  const handleInvite = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!email.trim()) return;

    setInviting(true);
    setError("");
    setSuccess("");

    try {
      const newMember = await addWorkspaceMember(workspaceId, {
        email: email.trim().toLowerCase(),
        role,
      });
      setSuccess(`Member ${newMember.user.full_name} (${newMember.user.email}) added.`);
      setEmail("");
      await fetchMembersAndWorkspace();
    } catch (err) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("Failed to add member to workspace.");
      }
    } finally {
      setInviting(false);
    }
  };

  const handleRoleChange = async (targetUserId: string, newRole: WorkspaceRole) => {
    setError("");
    setSuccess("");

    try {
      await updateWorkspaceMemberRole(workspaceId, targetUserId, newRole);
      setSuccess("Member role updated successfully.");
      setMembers((prev) =>
        prev.map((m) => (m.user.id === targetUserId ? { ...m, role: newRole } : m)),
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to change member role.");
    }
  };

  const handleRemoveMember = async (targetUserId: string, memberName: string) => {
    if (!confirm(`Are you sure you want to remove ${memberName} from this workspace?`)) {
      return;
    }

    setError("");
    setSuccess("");

    try {
      await removeWorkspaceMember(workspaceId, targetUserId);
      setSuccess(`Member ${memberName} removed from workspace.`);
      setMembers((prev) => prev.filter((m) => m.user.id !== targetUserId));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to remove member.");
    }
  };

  const roleColors: Record<WorkspaceRole, string> = {
    admin: "text-red-400 bg-red-400/10 border-red-400/20",
    editor: "text-blue-400 bg-blue-400/10 border-blue-400/20",
    viewer: "text-emerald-400 bg-emerald-400/10 border-emerald-400/20",
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-slate-400">
        <div className="h-8 w-8 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin mb-3" />
        <p className="text-xs font-medium">Loading workspace team members…</p>
      </div>
    );
  }

  const isAdmin = workspace?.role === "admin";

  return (
    <div className="p-6 sm:p-8 max-w-7xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-violet-500/10 border border-violet-500/20 text-violet-400">
            <Users className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
              Team Members & Roles
            </h1>
            <p className="text-slate-400 text-xs sm:text-sm mt-0.5">
              Manage workspace collaborators, access permissions, and role-based policies.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold px-3 py-1 rounded-full bg-slate-900 border border-slate-800 text-slate-300">
            {members.length} Active {members.length === 1 ? "Member" : "Members"}
          </span>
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

      {/* Main Grid: Members List & Add Member Card */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left 2 Cols: Members List */}
        <div className="lg:col-span-2 space-y-4">
          <div className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-4">
            <h2 className="text-base font-bold text-white flex items-center gap-2 pb-3 border-b border-slate-800">
              <Users className="h-4 w-4 text-cyan-400" />
              Active Workspace Members ({members.length})
            </h2>

            <div className="space-y-3">
              {members.map((m) => {
                const isSelf = currentUser?.id === m.user.id;

                return (
                  <div
                    key={m.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-xl bg-slate-950/60 border border-slate-800/80 hover:border-slate-700 transition"
                  >
                    <div className="flex items-center gap-3.5 min-w-0">
                      <div className="h-10 w-10 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center font-bold text-xs text-slate-200 shrink-0">
                        {m.user.full_name.substring(0, 2).toUpperCase()}
                      </div>
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <p className="text-sm font-bold text-slate-100 truncate">
                            {m.user.full_name}
                          </p>
                          {isSelf && (
                            <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-cyan-500/20 text-cyan-300">
                              You
                            </span>
                          )}
                        </div>
                        <p className="text-xs text-slate-500 truncate">{m.user.email}</p>
                        <p className="text-[10px] text-slate-600 mt-0.5">
                          Joined {new Date(m.joined_at).toLocaleDateString()}
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 shrink-0">
                      {isAdmin && !isSelf ? (
                        <select
                          value={m.role}
                          onChange={(e) =>
                            handleRoleChange(m.user.id, e.target.value as WorkspaceRole)
                          }
                          className="field !py-1 !px-2.5 !text-xs bg-slate-900 cursor-pointer w-28"
                        >
                          <option value="viewer">Viewer</option>
                          <option value="editor">Editor</option>
                          <option value="admin">Admin</option>
                        </select>
                      ) : (
                        <span
                          className={`px-2.5 py-1 rounded-full text-xs font-semibold border capitalize ${
                            roleColors[m.role]
                          }`}
                        >
                          {m.role}
                        </span>
                      )}

                      {isAdmin && !isSelf && (
                        <button
                          type="button"
                          onClick={() => handleRemoveMember(m.user.id, m.user.full_name)}
                          className="p-1.5 rounded-lg text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-colors"
                          title="Remove member"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Role Permissions Guide */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800/80">
              <span className="text-xs font-bold text-red-400 uppercase">Admin</span>
              <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                Full workspace authority. Can invite members, change roles, modify settings, and manage all knowledge documents.
              </p>
            </div>
            <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800/80">
              <span className="text-xs font-bold text-blue-400 uppercase">Editor</span>
              <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                Can upload files, add text knowledge, start AI chat conversations, and use semantic vector search.
              </p>
            </div>
            <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800/80">
              <span className="text-xs font-bold text-emerald-400 uppercase">Viewer</span>
              <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                Read-only access. Can query the AI Assistant, view cited sources, and inspect uploaded documents.
              </p>
            </div>
          </div>
        </div>

        {/* Right Col: Invite Member Card */}
        <div>
          <div className="glass rounded-2xl bg-slate-900/40 border border-slate-800/80 p-6 space-y-4 sticky top-6">
            <h2 className="text-base font-bold text-white flex items-center gap-2 pb-3 border-b border-slate-800">
              <UserPlus className="h-4 w-4 text-violet-400" />
              Invite Team Member
            </h2>

            {isAdmin ? (
              <form onSubmit={handleInvite} className="space-y-4">
                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-300">
                    User Email Address
                  </label>
                  <div className="relative">
                    <Mail className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                    <input
                      type="email"
                      required
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="teammate@company.com"
                      className="field !pl-9 !text-xs"
                      disabled={inviting}
                    />
                  </div>
                  <p className="text-[11px] text-slate-500">
                    Must be registered with a ContextHub account.
                  </p>
                </div>

                <div className="space-y-1.5">
                  <label className="text-xs font-semibold text-slate-300">
                    Assign Role
                  </label>
                  <select
                    value={role}
                    onChange={(e) => setRole(e.target.value as WorkspaceRole)}
                    className="field !text-xs bg-slate-900/90 cursor-pointer"
                    disabled={inviting}
                  >
                    <option value="viewer">Viewer (Read-only questions)</option>
                    <option value="editor">Editor (Upload docs & chat)</option>
                    <option value="admin">Admin (Manage team & settings)</option>
                  </select>
                </div>

                <button
                  type="submit"
                  disabled={inviting || !email.trim()}
                  className="primary-button w-full !py-2.5 text-xs font-bold mt-2"
                >
                  {inviting ? "Adding Member…" : "Add Member to Workspace"}
                </button>
              </form>
            ) : (
              <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 text-xs text-slate-400 leading-relaxed">
                <ShieldAlert className="h-5 w-5 text-amber-400 mb-2" />
                Only workspace Administrators can invite new members or change team roles.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
