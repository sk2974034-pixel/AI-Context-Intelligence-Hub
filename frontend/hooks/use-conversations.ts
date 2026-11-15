"use client";

import { useCallback, useEffect, useState } from "react";
import {
  createConversation,
  deleteConversation,
  listConversations,
  renameConversation,
} from "@/services/chat-api";
import { Conversation } from "@/types/chat";

export function useConversations(workspaceId: string) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [total, setTotal] = useState(0);

  const loadConversations = useCallback(async () => {
    if (!workspaceId) return;
    setLoading(true);
    setError(null);
    try {
      const resp = await listConversations(workspaceId, 50, 0);
      setConversations(resp.items);
      setTotal(resp.total);
      if (resp.items.length > 0 && !selectedId) {
        setSelectedId(resp.items[0].id);
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load conversations");
    } finally {
      setLoading(false);
    }
  }, [workspaceId, selectedId]);

  useEffect(() => {
     
    void loadConversations();
  }, [loadConversations]);

  const createNewConversation = useCallback(
    async (title: string = "New Conversation") => {
      setError(null);
      try {
        const newConv = await createConversation(workspaceId, title);
        setConversations((prev) => [newConv, ...prev]);
        setTotal((prev) => prev + 1);
        setSelectedId(newConv.id);
        return newConv;
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Failed to create conversation";
        setError(msg);
        throw new Error(msg);
      }
    },
    [workspaceId],
  );

  const renameExistingConversation = useCallback(
    async (id: string, title: string) => {
      setError(null);
      try {
        const updated = await renameConversation(workspaceId, id, title);
        setConversations((prev) =>
          prev.map((c) => (c.id === id ? { ...c, title: updated.title } : c)),
        );
        return updated;
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Failed to rename conversation";
        setError(msg);
        throw new Error(msg);
      }
    },
    [workspaceId],
  );

  const deleteExistingConversation = useCallback(
    async (id: string) => {
      setError(null);
      try {
        await deleteConversation(workspaceId, id);
        setConversations((prev) => prev.filter((c) => c.id !== id));
        setTotal((prev) => Math.max(0, prev - 1));
        if (selectedId === id) {
          setSelectedId(() => {
            const remaining = conversations.filter((c) => c.id !== id);
            return remaining.length > 0 ? remaining[0].id : null;
          });
        }
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Failed to delete conversation";
        setError(msg);
        throw new Error(msg);
      }
    },
    [workspaceId, selectedId, conversations],
  );

  return {
    conversations,
    loading,
    error,
    selectedId,
    total,
    setSelectedId,
    loadConversations,
    createNewConversation,
    renameExistingConversation,
    deleteExistingConversation,
  };
}
