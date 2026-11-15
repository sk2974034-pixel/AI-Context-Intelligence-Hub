"use client";

import Link from "next/link";
import { usePathname, useRouter, useParams } from "next/navigation";
import { ReactNode, useEffect, useState } from "react";
import {
  ApiError,
  getCurrentUser,
  getWorkspace,
  logout,
  User,
  Workspace,
  WorkspaceRole,
} from "@/lib/api";
import {
  Layers,
  LayoutDashboard,
  Database,
  MessageSquare,
  BarChart,
  Users,
  Settings as SettingsIcon,
  LogOut,
  ChevronLeft,
  Menu,
  X,
  Sparkles,
  Shield,
} from "lucide-react";

export default function WorkspaceLayout({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const params = useParams();
  const workspaceId = params.workspaceId as string;

  const [user, setUser] = useState<User | null>(null);
  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [loading, setLoading] = useState(true);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  useEffect(() => {
    async function loadData() {
      try {
        const currentUser = await getCurrentUser();
        setUser(currentUser);

        if (workspaceId) {
          const ws = await getWorkspace(workspaceId);
          setWorkspace(ws);
        }
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
          router.replace("/login");
        }
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [router, workspaceId]);

  const handleLogout = async () => {
    try {
      await logout();
      router.replace("/login");
      router.refresh();
    } catch {
      router.replace("/login");
    }
  };

  if (loading || !user || !workspace) {
    return (
      <main className="min-h-screen bg-[#050913] flex items-center justify-center text-slate-400">
        <div className="flex flex-col items-center gap-3">
          <div className="h-8 w-8 rounded-full border-2 border-cyan-400 border-t-transparent animate-spin" />
          <p className="text-xs font-medium">Loading workspace environment…</p>
        </div>
      </main>
    );
  }

  const roleColors: Record<WorkspaceRole, string> = {
    admin: "text-red-400 bg-red-400/10 border-red-400/20",
    editor: "text-blue-400 bg-blue-400/10 border-blue-400/20",
    viewer: "text-emerald-400 bg-emerald-400/10 border-emerald-400/20",
  };

  const navItems = [
    { href: `/workspaces/${workspaceId}`, label: "Overview", icon: LayoutDashboard },
    { href: `/workspaces/${workspaceId}/knowledge`, label: "Knowledge", icon: Database },
    { href: `/workspaces/${workspaceId}/chat`, label: "AI Chat", icon: MessageSquare },
    { href: `/workspaces/${workspaceId}/analytics`, label: "Analytics", icon: BarChart },
    { href: `/workspaces/${workspaceId}/members`, label: "Members", icon: Users },
    { href: `/workspaces/${workspaceId}/settings`, label: "Settings", icon: SettingsIcon },
  ];

  return (
    <div className="min-h-screen flex bg-[#050913] text-slate-100">
      {/* Mobile Backdrop */}
      {isMobileMenuOpen && (
        <div
          onClick={() => setIsMobileMenuOpen(false)}
          className="fixed inset-0 z-40 bg-slate-950/80 backdrop-blur-sm lg:hidden"
        />
      )}

      {/* Workspace Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-64 flex-col border-r border-slate-800/80 bg-[#02050e] transition-transform duration-200 lg:static lg:translate-x-0 ${
          isMobileMenuOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        {/* Brand & Workspace Name */}
        <div className="p-4 border-b border-slate-800/80 space-y-3">
          <div className="flex items-center justify-between">
            <Link
              href="/dashboard"
              className="flex items-center gap-2 text-xs text-slate-400 hover:text-white transition-colors"
            >
              <ChevronLeft className="h-3.5 w-3.5" />
              <span>Back to Dashboard</span>
            </Link>
            <button
              onClick={() => setIsMobileMenuOpen(false)}
              className="p-1 rounded-lg text-slate-400 hover:text-white lg:hidden"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          <div className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 flex items-center justify-between gap-2">
            <div className="min-w-0">
              <p className="text-xs font-bold text-slate-100 truncate">
                {workspace.name}
              </p>
              <p className="text-[10px] text-slate-500 truncate">
                {workspace.description || "Workspace context"}
              </p>
            </div>
            <span
              className={`px-2 py-0.5 rounded-full text-[9px] font-semibold border uppercase shrink-0 ${roleColors[workspace.role]}`}
            >
              {workspace.role}
            </span>
          </div>
        </div>

        {/* Navigation Menu */}
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setIsMobileMenuOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-medium transition-colors ${
                  isActive
                    ? "bg-cyan-500/10 text-cyan-300 border border-cyan-500/20 shadow-sm"
                    : "text-slate-400 hover:bg-slate-900/60 hover:text-slate-200"
                }`}
              >
                <item.icon className={`h-4 w-4 ${isActive ? "text-cyan-400" : "text-slate-400"}`} />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        {/* User Info & Logout */}
        <div className="p-4 border-t border-slate-800/80 bg-[#01030a]">
          <div className="flex items-center gap-3 mb-3">
            <div className="h-8 w-8 rounded-full bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center shrink-0">
              <span className="text-xs font-bold text-cyan-300">
                {user.full_name.substring(0, 2).toUpperCase()}
              </span>
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-xs font-semibold text-slate-200 truncate">{user.full_name}</p>
              <p className="text-[10px] text-slate-500 truncate">{user.email}</p>
            </div>
          </div>

          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium text-slate-400 hover:text-red-400 hover:bg-red-500/10 transition-colors border border-transparent hover:border-red-500/20"
          >
            <LogOut className="h-3.5 w-3.5" />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      {/* Main Workspace Frame */}
      <main className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Mobile Header Bar */}
        <div className="lg:hidden h-14 border-b border-slate-800/80 bg-[#02050e] px-4 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <button
              onClick={() => setIsMobileMenuOpen(true)}
              className="p-1.5 rounded-lg border border-slate-800 bg-slate-900 text-slate-400"
            >
              <Menu className="h-4 w-4" />
            </button>
            <span className="text-xs font-bold text-white truncate max-w-[180px]">
              {workspace.name}
            </span>
          </div>
          <Link
            href={`/workspaces/${workspaceId}/chat`}
            className="primary-button text-xs !py-1 !px-2.5"
          >
            AI Chat
          </Link>
        </div>

        <div className="flex-1 overflow-y-auto">
          {children}
        </div>
      </main>
    </div>
  );
}
