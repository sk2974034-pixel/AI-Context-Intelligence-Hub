"use client";

import React, { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { getWorkspace, Workspace } from "@/lib/api";
import { ChatLayout } from "@/components/chat/ChatLayout";

export default function WorkspaceChatDirectPage() {
  const params = useParams<{ workspaceId: string }>();
  const workspaceId = params?.workspaceId;

  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!workspaceId) return;
     
    setLoading(true);
    getWorkspace(workspaceId)
      .then(setWorkspace)
      .catch((err) => console.error("Failed to load workspace:", err))
      .finally(() => setLoading(false));
  }, [workspaceId]);

  if (!workspaceId) {
    return (
      <div className="flex h-full items-center justify-center text-slate-400">
        Invalid workspace ID.
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-950 text-slate-400">
        Loading workspace AI chat…
      </div>
    );
  }

  return (
    <div className="h-full bg-slate-950 text-slate-100 flex">
      <ChatLayout
        workspaceId={workspaceId}
        workspaceName={workspace?.name}
      />
    </div>
  );
}
