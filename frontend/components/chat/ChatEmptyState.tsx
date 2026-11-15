"use client";

import React from "react";
import { Sparkles, ArrowRight, FileText, Target, HelpCircle, Cpu, AlertTriangle } from "lucide-react";

interface ChatEmptyStateProps {
  onSelectPrompt: (promptText: string) => void;
  workspaceName?: string;
}

const SUGGESTED_PROMPTS = [
  {
    title: "Summarize our latest documents",
    icon: FileText,
    prompt: "Summarize the key information and takeaways from our uploaded workspace documents.",
  },
  {
    title: "What are our strategic goals?",
    icon: Target,
    prompt: "What are our strategic goals, roadmaps, and key performance targets outlined in the context?",
  },
  {
    title: "Find relevant onboarding procedures",
    icon: HelpCircle,
    prompt: "Find the relevant onboarding procedures, setups, and workflows documented for the team.",
  },
  {
    title: "Explain our architecture",
    icon: Cpu,
    prompt: "Explain our system architecture, database choices, vector indexing, and pipeline design.",
  },
  {
    title: "What are the key risks?",
    icon: AlertTriangle,
    prompt: "What are the key risks, technical bottlenecks, or watch-outs mentioned across our documentation?",
  },
];

export function ChatEmptyState({ onSelectPrompt, workspaceName }: ChatEmptyStateProps) {
  return (
    <div className="flex h-full flex-col items-center justify-center p-6 text-center max-w-2xl mx-auto my-auto">
      <div className="relative mb-6">
        <div className="absolute -inset-1 rounded-full bg-gradient-to-r from-cyan-500 to-indigo-500 opacity-25 blur-lg" />
        <div className="relative flex h-14 w-14 items-center justify-center rounded-2xl border border-cyan-500/30 bg-slate-900/90 text-cyan-400 shadow-xl backdrop-blur-md">
          <Sparkles className="h-7 w-7" />
        </div>
      </div>

      <h2 className="text-2xl sm:text-3xl font-bold tracking-tight text-white">
        Ask your workspace anything.
      </h2>
      <p className="mt-2 text-xs sm:text-sm text-slate-400 max-w-md leading-relaxed">
        Search your team&rsquo;s knowledge and get grounded AI answers backed by semantic retrieval from Qdrant and Groq.
      </p>

      <div className="mt-8 grid w-full gap-2.5 sm:grid-cols-2 text-left">
        {SUGGESTED_PROMPTS.map((item, index) => (
          <button
            key={index}
            type="button"
            onClick={() => onSelectPrompt(item.prompt)}
            className="group relative flex items-center justify-between rounded-xl border border-slate-800/80 bg-slate-900/40 p-3.5 transition-all duration-150 hover:border-cyan-500/50 hover:bg-slate-900/80 hover:shadow-md focus:outline-none"
          >
            <div className="flex items-center gap-2.5 min-w-0">
              <item.icon className="h-4 w-4 text-cyan-400 shrink-0 group-hover:scale-110 transition-transform" />
              <span className="text-xs font-semibold text-slate-200 group-hover:text-cyan-300 truncate">
                {item.title}
              </span>
            </div>
            <ArrowRight className="h-3.5 w-3.5 text-slate-500 group-hover:text-cyan-400 shrink-0 group-hover:translate-x-0.5 transition-transform" />
          </button>
        ))}
      </div>
    </div>
  );
}
