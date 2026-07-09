import type { ClaimResponse, DecisionBody } from "@/types/claim"
import { cn } from "@/lib/utils"
import { useState } from "react"
import { AlertTriangle, CheckCircle2, XCircle, Send, Loader2 } from "lucide-react"
import { makeDecision } from "@/lib/api"

interface RecommendationCardProps {
  claim: ClaimResponse
  onDecided: () => void
}

const levelConfig: Record<string, { color: string; icon: typeof AlertTriangle }> = {
  LOW: { color: "border-positive/30 bg-positive/5", icon: CheckCircle2 },
  MEDIUM: { color: "border-warning/30 bg-warning/5", icon: AlertTriangle },
  HIGH: { color: "border-orange-400/30 bg-orange-50", icon: AlertTriangle },
  CRITICAL: { color: "border-negative/30 bg-negative/5", icon: XCircle },
}

export default function RecommendationCard({ claim, onDecided }: RecommendationCardProps) {
  const cfg = levelConfig[claim.overall_risk_level] || levelConfig.HIGH
  const Icon = cfg.icon
  const [decision, setDecision] = useState<DecisionBody>({ decision: "CONDITIONAL", notes: "" })
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit() {
    setSubmitting(true)
    try {
      await makeDecision(claim.id, decision)
      onDecided()
    } catch (e) {
      alert(e instanceof Error ? e.message : "Failed to submit decision")
    } finally {
      setSubmitting(false)
    }
  }

  const alreadyDecided = claim.human_decision !== null

  return (
    <div className={cn("animate-slide-in rounded-lg border-2 p-5", cfg.color)}>
      <div className="mb-3 flex items-center gap-2">
        <Icon size={20} className={claim.overall_risk_level === "LOW" ? "text-positive" : "text-negative"} />
        <span className="font-display text-lg font-semibold">{claim.overall_risk_level}</span>
        <span className="ml-auto text-sm text-muted">
          {claim.overall_risk_score}/100
        </span>
      </div>

      <div className="mb-3">
        <div className="text-xs font-medium text-muted uppercase tracking-wider">Recommendation</div>
        <div className="font-display text-xl font-bold">{claim.final_recommendation}</div>
      </div>

      <div className="mb-3">
        <div className="text-xs font-medium text-muted uppercase tracking-wider">Rationale</div>
        <p className="text-sm leading-relaxed text-text-secondary">{claim.rationale}</p>
      </div>

      {claim.settlement_amount > 0 && (
        <div className="mb-3">
          <div className="text-xs font-medium text-muted uppercase tracking-wider">Settlement</div>
          <div className="font-display text-lg font-semibold">
            KES {claim.settlement_amount.toLocaleString()}
          </div>
        </div>
      )}

      {/* Conditions + Actions */}
      {claim.conditions?.length > 0 && (
        <div className="mb-2 text-sm">
          <span className="text-xs font-medium text-muted uppercase tracking-wider">Conditions</span>
          <ul className="mt-0.5 list-inside list-disc text-text-secondary">
            {claim.conditions.map((c, i) => <li key={i}>{c}</li>)}
          </ul>
        </div>
      )}

      {alreadyDecided ? (
        <div className="mt-3 rounded-md bg-surface p-3 text-sm">
          <span className="font-medium">
            {claim.human_decision === "APPROVE" ? "✅ Approved" :
             claim.human_decision === "REJECT" ? "❌ Rejected" : "🔶 Conditional"}
          </span>
          {claim.human_decision_notes && (
            <p className="mt-1 text-text-secondary">{claim.human_decision_notes}</p>
          )}
        </div>
      ) : (
        <div className="mt-4 space-y-3">
          <div className="flex gap-2">
            {(["APPROVE", "CONDITIONAL", "REJECT"] as const).map((d) => (
              <button
                key={d}
                onClick={() => setDecision((p) => ({ ...p, decision: d }))}
                className={cn(
                  "flex-1 rounded-md border px-3 py-1.5 text-xs font-semibold uppercase tracking-wider transition-all",
                  decision.decision === d
                    ? d === "APPROVE" ? "border-positive bg-positive text-white"
                      : d === "REJECT" ? "border-negative bg-negative text-white"
                      : "border-warning bg-warning text-white"
                    : "border-border bg-surface text-muted hover:bg-border/40",
                )}
              >
                {d === "CONDITIONAL" ? "COND." : d}
              </button>
            ))}
          </div>
          <textarea
            placeholder="Decision notes (optional)"
            value={decision.notes}
            onChange={(e) => setDecision((p) => ({ ...p, notes: e.target.value }))}
            className="w-full resize-none rounded-md border border-border bg-surface p-2 text-sm text-text outline-none focus:border-primary-light focus:ring-1 focus:ring-primary-light"
            rows={2}
          />
          <button
            onClick={handleSubmit}
            disabled={submitting}
            className="flex w-full items-center justify-center gap-2 rounded-md bg-primary px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-primary-light disabled:opacity-50"
          >
            {submitting ? <Loader2 size={14} className="animate-spin" /> : <Send size={14} />}
            {submitting ? "Submitting..." : "Submit Decision"}
          </button>
        </div>
      )}
    </div>
  )
}
