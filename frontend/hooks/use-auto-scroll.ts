"use client";

import { useCallback, useEffect, useRef, useState } from "react";

export function useAutoScroll<T extends HTMLElement = HTMLDivElement>(
  dependencies: unknown[] = [],
) {
  const containerRef = useRef<T | null>(null);
  const [shouldAutoScroll, setShouldAutoScroll] = useState(true);

  const scrollToBottom = useCallback((smooth: boolean = true) => {
    if (!containerRef.current) return;
    const { scrollHeight, clientHeight } = containerRef.current;
    containerRef.current.scrollTo({
      top: scrollHeight - clientHeight,
      behavior: smooth ? "smooth" : "auto",
    });
  }, []);

  const handleScroll = useCallback(() => {
    if (!containerRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = containerRef.current;
    // Consider "at bottom" if within 60px of the bottom
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 60;
    setShouldAutoScroll(isAtBottom);
  }, []);

  useEffect(() => {
    if (shouldAutoScroll) {
      scrollToBottom(false);
    }
     
  }, dependencies);

  return {
    containerRef,
    scrollToBottom,
    handleScroll,
    shouldAutoScroll,
  };
}
