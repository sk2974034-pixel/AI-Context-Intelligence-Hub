"use client";

import { useCallback, useState } from "react";
import { searchConversations } from "@/services/chat-api";
import { ConversationSearchItem } from "@/types/chat";

export function useConversationSearch(workspaceId: string) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<ConversationSearchItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [total, setTotal] = useState(0);

  const executeSearch = useCallback(
    async (searchQuery: string) => {
      setQuery(searchQuery);
      if (!workspaceId || !searchQuery.trim()) {
        setResults([]);
        setTotal(0);
        return;
      }
      setLoading(true);
      setError(null);
      try {
        const resp = await searchConversations(workspaceId, searchQuery, 30, 0);
        setResults(resp.items);
        setTotal(resp.total);
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : "Search failed");
      } finally {
        setLoading(false);
      }
    },
    [workspaceId],
  );

  const clearSearch = useCallback(() => {
    setQuery("");
    setResults([]);
    setTotal(0);
    setError(null);
  }, []);

  return {
    query,
    results,
    loading,
    error,
    total,
    executeSearch,
    clearSearch,
  };
}
