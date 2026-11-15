"use client";

import { useEffect, useState, FormEvent } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  getWorkspace,
  updateWorkspace,
  deleteWorkspace,
  getAIHealth,
  getSystemHealth,
  Workspace,
  AIHealthResponse,
  HealthResponse,
} from "@/lib/api";
import {
  Settings,
  HardDrive,
  Cpu,
  AlertTriangle,
  Shield,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Lock,
  Layers,
  Database,
  Trash2,
} from "lucide-react";

export default function SettingsPage() {
  const params = useParams();
  const router = useRouter();
  const workspaceId = params.workspaceId as string;

  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [aiHealth, setAiHealth] = useState<AIHealthResponse | null>(null);
  const [systemHealth, setSystemHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [similarityThreshold, setSimilarityThreshold] = useState(0.25);
  const [topK, setTopK] = useState(5);

  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    async function loadData() {
      try {
        const [ws, aiH, sysH] = await Promise.all([
          getWorkspace(workspaceId),
          getAIHealth().catch(() => null),
          getSystemHealth().catch(() => null),
        ]);
        setWorkspace(ws);
        setName(ws.name);
        setDescription(ws.description || "");
        setAiHealth(aiH);
        setSystemHealth(sysH);
      } catch (err) {
        console.error("Failed to load settings", err);
      } finally {
        setLoading(false);
      }
    }

    if (workspaceId) {
      loadData();
    }
  }, [workspaceId]);

  const handleSaveGeneral = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!name.trim()) return;

    setSaving(true);
    setError("");
    setSuccess("");

    try {
      const updated = await updateWorkspace(workspaceId, {
        name: name.trim(),
        description: description.trim() || undefined,
      });
      setWorkspace(updated);
      setSuccess("Workspace settings updated successfully.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update workspace settings.");
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteWorkspace = async () => {
    if (!confirm(`Are you absolutely sure you want to delete "${workspace?.name}"? All documents, vectors, conversations, and member accesses will be permanently deleted.`)) {
      return;
    }

    const confirmName = prompt(`Type "${workspace?.name}" to confirm deletion:`);
    if (confirmName !== workspace?.name) {
      alert("Workspace name mismatch. Deletion cancelled.");
      return;
    }

    setDeleting(true);
    setError("");

    try {
      await deleteWorkspace(workspaceId);
      router.replace("/dashboard/workspaces");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete workspace.");
      setDeleting(false);
    }
  };

  if (loading || !workspace) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-slate-400">
        <div className="h-8 w-8 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin mb-3" />
        <p className="text-xs font-medium">Loading workspace settings…</p>
      </div>
    );
  }

  const isAdmin = workspace.role === "admin";

  return (
    <div className="p-6 sm:p-8 max-w-4xl mx-auto pb-24 space-y-8">
      {/* Header */}
      <div className="flex items-center gap-3 pb-4 border-b border-slate-800">
        <div className="p-2 rounded-xl bg-slate-800 border border-slate-700 text-slate-300">
          <Settings className="h-5 w-5" />
        </div>
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
            Workspace Settings
          </h1>
          <p className="text-slate-400 text-xs sm:text-sm mt-0.5">
            Configure general metadata, AI generation parameters, vector storage, and security policies.
          </p>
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

      <div className="space-y-8">
        {/* General Settings Section */}
        <section className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-5">
          <div className="flex items-center gap-2 pb-3 border-b border-slate-800">
            <Settings className="h-4 w-4 text-cyan-400" />
            <h2 className="text-base font-bold text-white">General Information</h2>
          </div>

          <form onSubmit={handleSaveGeneral} className="space-y-4 max-w-xl">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">
                Workspace Name
              </label>
              <input
                type="text"
                required
                minLength={2}
                maxLength={120}
                className="field !text-sm"
                value={name}
                onChange={(e) => setName(e.target.value)}
                disabled={!isAdmin || saving}
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">
                Workspace Description
              </label>
              <textarea
                className="field !text-xs min-h-[90px]"
                maxLength={500}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                disabled={!isAdmin || saving}
                placeholder="What knowledge and workflows are managed here?"
              />
            </div>

            {isAdmin && (
              <div className="pt-2">
                <button
                  type="submit"
                  disabled={saving || !name.trim()}
                  className="primary-button text-xs !py-2 !px-5 font-bold"
                >
                  {saving ? "Saving Changes…" : "Save Changes"}
                </button>
              </div>
            )}
          </form>
        </section>

        {/* AI & Generation Engine Section */}
        <section className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-5">
          <div className="flex items-center gap-2 pb-3 border-b border-slate-800">
            <Cpu className="h-4 w-4 text-indigo-400" />
            <h2 className="text-base font-bold text-white">AI Engine & Model Configuration</h2>
          </div>

          <div className="space-y-5 max-w-xl text-xs">
            <div className="space-y-1.5">
              <label className="font-semibold text-slate-300">Active LLM Provider</label>
              <input
                type="text"
                className="field !bg-slate-950/60 !text-xs font-mono"
                disabled
                value={`Groq API Engine (${aiHealth?.model || "openai/gpt-oss-120b"})`}
              />
              <p className="text-[11px] text-slate-500">
                Provider and model parameters are managed at the infrastructure layer for low latency and high availability.
              </p>
            </div>

            <div className="space-y-1.5">
              <div className="flex justify-between items-center font-semibold text-slate-300">
                <span>Default Similarity Threshold</span>
                <span className="font-mono text-cyan-400">
                  {(similarityThreshold * 100).toFixed(0)}%
                </span>
              </div>
              <input
                type="range"
                min="0.1"
                max="0.8"
                step="0.05"
                value={similarityThreshold}
                onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
                className="w-full accent-cyan-400 cursor-pointer"
              />
              <p className="text-[11px] text-slate-500">
                Minimum cosine similarity score required for context chunks to be cited by the AI.
              </p>
            </div>

            <div className="space-y-1.5">
              <div className="flex justify-between items-center font-semibold text-slate-300">
                <span>Default Top-K Retrieved Chunks</span>
                <span className="font-mono text-cyan-400">{topK}</span>
              </div>
              <input
                type="range"
                min="1"
                max="15"
                value={topK}
                onChange={(e) => setTopK(parseInt(e.target.value))}
                className="w-full accent-cyan-400 cursor-pointer"
              />
              <p className="text-[11px] text-slate-500">
                Maximum number of semantically similar chunks injected into the Groq generation context.
              </p>
            </div>
          </div>
        </section>

        {/* Knowledge & Vector Store Section */}
        <section className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-5">
          <div className="flex items-center gap-2 pb-3 border-b border-slate-800">
            <HardDrive className="h-4 w-4 text-cyan-400" />
            <h2 className="text-base font-bold text-white">Knowledge & Vector Indexing</h2>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <p className="text-slate-500">Vector Embeddings</p>
              <p className="font-semibold text-slate-200 mt-1">all-MiniLM-L6-v2</p>
              <p className="text-[11px] text-cyan-400 font-mono mt-0.5">384 Dimensions</p>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <p className="text-slate-500">Vector Database</p>
              <p className="font-semibold text-slate-200 mt-1">Qdrant Vector DB</p>
              <p className="text-[11px] text-emerald-400 font-mono mt-0.5">Cosine Similarity</p>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <p className="text-slate-500">Chunk Size</p>
              <p className="font-semibold text-slate-200 mt-1">500 Tokens</p>
              <p className="text-[11px] text-slate-500 mt-0.5">Optimal context length</p>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800">
              <p className="text-slate-500">Chunk Overlap</p>
              <p className="font-semibold text-slate-200 mt-1">50 Tokens</p>
              <p className="text-[11px] text-slate-500 mt-0.5">Maintains semantic continuity</p>
            </div>
          </div>
        </section>

        {/* Security & Privacy Section */}
        <section className="glass rounded-2xl bg-slate-900/30 border border-slate-800/80 p-6 space-y-4">
          <div className="flex items-center gap-2 pb-3 border-b border-slate-800">
            <Shield className="h-4 w-4 text-emerald-400" />
            <h2 className="text-base font-bold text-white">Security & Tenant Isolation</h2>
          </div>

          <div className="space-y-3 text-xs text-slate-400">
            <div className="flex items-start gap-2.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
              <p>
                <strong>Tenant Boundary Isolation:</strong> All documents, memory records, and Qdrant vector points are strictly filtered by workspace ID.
              </p>
            </div>
            <div className="flex items-start gap-2.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
              <p>
                <strong>Secure Cookie Authentication:</strong> JWT tokens are stored exclusively in HttpOnly, SameSite=Lax browser cookies to prevent XSS exfiltration.
              </p>
            </div>
            <div className="flex items-start gap-2.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
              <p>
                <strong>Zero Secret Leakage:</strong> Database credentials and Groq API keys reside on the server runtime and are never passed to the client.
              </p>
            </div>
          </div>
        </section>

        {/* Danger Zone Section */}
        {isAdmin && (
          <section className="glass rounded-2xl bg-red-950/10 border border-red-900/50 p-6 space-y-4">
            <div className="flex items-center gap-2 pb-3 border-b border-red-900/40">
              <AlertTriangle className="h-4 w-4 text-red-400" />
              <h2 className="text-base font-bold text-red-300">Danger Zone</h2>
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-xl bg-red-950/20 border border-red-900/30">
              <div>
                <p className="text-sm font-bold text-slate-200">Delete Workspace</p>
                <p className="text-xs text-slate-400 mt-0.5">
                  Permanently remove this workspace, its documents, vector collections, and chat logs.
                </p>
              </div>

              <button
                type="button"
                onClick={handleDeleteWorkspace}
                disabled={deleting}
                className="px-4 py-2 rounded-xl bg-red-500/10 border border-red-500/30 text-xs font-bold text-red-300 hover:bg-red-500/20 transition-colors shrink-0 flex items-center gap-1.5"
              >
                <Trash2 className="h-3.5 w-3.5" />
                <span>{deleting ? "Deleting…" : "Delete Workspace"}</span>
              </button>
            </div>
          </section>
        )}
      </div>
    </div>
  );
}
