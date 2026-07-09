import type { NodeState } from "@/types/claim"
import { Terminal, CheckCircle2, Loader2 } from "lucide-react"

interface ToolCallPanelProps {
  node: NodeState | null
}

export default function ToolCallPanel({ node }: ToolCallPanelProps) {
  if (!node) {
    return (
      <div className="flex h-full items-center justify-center text-sm text-muted">
        <Terminal size={20} className="mr-2 opacity-40" />
        Select a node to inspect its tool calls
      </div>
    )
  }

  if (node.toolCalls.length === 0) {
    return (
      <div className="flex h-full items-center justify-center text-sm text-muted">
        {node.status === "idle" ? "Waiting..." : "No tool calls for this node"}
      </div>
    )
  }

  return (
    <div className="space-y-3 text-xs">
      {node.toolCalls.map((tc, i) => (
        <div key={i} className="animate-slide-in rounded-md border border-border bg-surface p-3">
          <div className="mb-2 flex items-center gap-2 font-medium text-text">
            {tc.status === "running" ? (
              <Loader2 size={14} className="animate-spin text-accent" />
            ) : (
              <CheckCircle2 size={14} className="text-positive" />
            )}
            <span className="font-body">{tc.tool}</span>
            <span className="ml-auto text-[10px] text-muted">
              {tc.status === "running" ? "running" : "done"}
            </span>
          </div>
          {tc.input && (
            <div className="mb-1.5">
              <div className="mb-0.5 text-[10px] font-medium text-muted uppercase tracking-wider">Input</div>
              <pre className="overflow-x-auto rounded bg-[#F8F7F4] p-2 font-mono text-[10px] leading-relaxed text-text-secondary">
                {tc.input.slice(0, 500)}
                {tc.input.length > 500 ? "…" : ""}
              </pre>
            </div>
          )}
          {tc.output && (
            <div>
              <div className="mb-0.5 text-[10px] font-medium text-muted uppercase tracking-wider">Output</div>
              <pre className="overflow-x-auto rounded bg-green-50/50 p-2 font-mono text-[10px] leading-relaxed text-text-secondary">
                {tc.output.slice(0, 500)}
                {tc.output.length > 500 ? "…" : ""}
              </pre>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
