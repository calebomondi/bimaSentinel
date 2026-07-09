import { useEffect, useState } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { getClaim, getInvestigationStreamUrl } from "@/lib/api"
import { useSSE } from "@/hooks/useSSE"
import type { ClaimResponse } from "@/types/claim"
import AgentFlow from "@/components/investigation/AgentFlow"
import ToolCallPanel from "@/components/investigation/ToolCallPanel"
import LLMStreamPanel from "@/components/investigation/LLMStreamPanel"
import RecommendationCard from "@/components/investigation/RecommendationCard"
import SMSPreview from "@/components/investigation/SMSPreview"
import { ArrowLeft, X, Loader2, AlertCircle, CheckCircle2 } from "lucide-react"

export default function Investigation() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [claim, setClaim] = useState<ClaimResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [activeNode, setActiveNode] = useState<string | null>(null)

  const streamUrl = id ? getInvestigationStreamUrl(id) : null
  const { state, reset } = useSSE(streamUrl, id)

  useEffect(() => {
    if (!id) return
    getClaim(id)
      .then(setClaim)
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [id])

  // Refresh claim data when streaming completes
  useEffect(() => {
    if (state.complete && id && !state.error) {
      getClaim(id).then(setClaim)
    }
  }, [state.complete, id, state.error])

  const selectedNode = activeNode ? state.nodes[activeNode] : null
  const isComplete = state.complete
  const isRunning = Object.values(state.nodes).some((n) => n.status === "running")

  return (
    <div className="animate-fade-in">
      {/* Header */}
      <div className="mb-6 flex items-center gap-3">
        <button
          onClick={() => {
            if (activeNode) {
              setActiveNode(null)
            } else {
              navigate("/dashboard")
            }
          }}
          className="flex items-center gap-1 text-sm text-muted hover:text-text"
        >
          <ArrowLeft size={16} />
          {activeNode ? "Close" : "Back"}
        </button>
        <div className="h-4 w-px bg-border" />
        <span className="font-display text-lg font-semibold text-primary">
          {claim?.vehicle_registration || "Claim"}
        </span>
        <span className="text-sm text-muted">#{id}</span>

        {loading && <Loader2 size={16} className="ml-auto animate-spin text-muted" />}

        <div className="ml-auto flex items-center gap-2">
          {state.error ? (
            <span className="flex items-center gap-1 text-xs text-negative">
              <AlertCircle size={12} /> Error
            </span>
          ) : isComplete ? (
            <span className="flex items-center gap-1 text-xs text-positive">
              <CheckCircle2 size={12} /> Complete
            </span>
          ) : isRunning ? (
            <span className="flex items-center gap-1 text-xs text-accent">
              <Loader2 size={12} className="animate-spin" /> Investigating
            </span>
          ) : (
            <span className="text-xs text-muted">Ready</span>
          )}
        </div>
      </div>

      {/* Main content (always visible) */}
      <div className="w-full space-y-4">
        {/* Agent Flow Graph */}
        <div className="rounded-lg border border-border bg-surface p-5">
          <h2 className="mb-4 font-display text-base font-semibold text-primary">Agent Investigation</h2>
          <AgentFlow state={state} activeNode={activeNode} onNodeClick={setActiveNode} />

          {state.error && (
            <div className="mt-4 rounded-md border border-negative/20 bg-negative/5 p-3 text-sm text-negative">
              <strong>Error:</strong> {state.error}
            </div>
          )}
        </div>

        {/* LLM Streaming — always visible during investigation */}
        <LLMStreamPanel tokens={state.llmTokens} />

        {/* Recommendation — shown when streaming is complete */}
        {claim && isComplete && (
          <RecommendationCard
            claim={claim}
            onDecided={() => getClaim(id!).then(setClaim)}
          />
        )}

        {/* SMS Preview */}
        {claim && (
          <SMSPreview
            smsBody={claim.sms_body || state.nodes.run_communication?.toolCalls
              .find((t) => t.tool === "generate_sms")?.output?.slice(0, 300) || ""}
            sendSms={claim.send_sms ?? false}
            phone={claim.customer_phone || ""}
          />
        )}
      </div>

      {/* Overlay drawer — only for node-specific tool call inspection */}
      {selectedNode && (
        <>
          <div
            className="fixed inset-0 z-40 bg-black/10"
            onClick={() => setActiveNode(null)}
          />
          <div className="fixed right-0 top-16 z-50 flex h-[calc(100vh-4rem)] w-[440px] animate-slide-in flex-col border-l border-border bg-surface shadow-xl">
            <div className="flex items-center justify-between border-b border-border px-6 py-4">
              <h3 className="font-display text-sm font-semibold text-primary">
                {selectedNode.name
                  .replace("run_", "")
                  .replace(/_/g, " ")
                  .replace(/\b\w/g, (c) => c.toUpperCase())}
                {" — "}
                {selectedNode.status === "complete" ? "Tool Calls" : "Running"}
              </h3>
              <button
                onClick={() => setActiveNode(null)}
                className="flex items-center gap-1 rounded-md p-1 text-sm text-muted hover:bg-border/40 hover:text-text"
              >
                <X size={16} />
              </button>
            </div>
            <div className="flex-1 space-y-4 overflow-y-auto p-6">
              <ToolCallPanel node={selectedNode} />
            </div>
          </div>
        </>
      )}
    </div>
  )
}
