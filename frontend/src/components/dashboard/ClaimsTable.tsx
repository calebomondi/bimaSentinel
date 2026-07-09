import type { ClaimSummary } from "@/types/claim"
import { useNavigate } from "react-router-dom"
import { cn } from "@/lib/utils"
import RiskBadge from "./RiskBadge"
import { SearchX } from "lucide-react"

interface ClaimsTableProps {
  claims: ClaimSummary[]
}

const statusColors: Record<string, string> = {
  pending: "bg-border/40 text-muted",
  investigating: "bg-amber-50 text-accent",
  completed: "bg-positive/10 text-positive",
  finalized: "bg-primary/10 text-primary",
}

export default function ClaimsTable({ claims }: ClaimsTableProps) {
  const navigate = useNavigate()

  if (claims.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-muted">
        <SearchX size={40} className="mb-3 opacity-40" />
        <p className="font-display text-lg">No claims yet</p>
        <p className="text-sm">Submit a claim to get started</p>
      </div>
    )
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-border bg-surface">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border bg-[#F8F7F4] text-left text-xs font-medium uppercase tracking-wider text-muted">
            <th className="px-4 py-3">Vehicle</th>
            <th className="px-4 py-3">Customer</th>
            <th className="px-4 py-3">Risk</th>
            <th className="px-4 py-3">Status</th>
            <th className="px-4 py-3">Recommendation</th>
            <th className="px-4 py-3">Decision</th>
            <th className="px-4 py-3">Date</th>
            <th className="px-4 py-3" />
          </tr>
        </thead>
        <tbody>
          {claims.map((c) => (
            <tr
              key={c.id}
              className="cursor-pointer border-b border-border/50 transition-colors last:border-0 hover:bg-[#F8F7F4]/50"
              onClick={() => navigate(`/claims/${c.id}`)}
            >
              <td className="px-4 py-3 font-medium">{c.vehicle_registration}</td>
              <td className="px-4 py-3 text-text-secondary">{c.customer_name}</td>
              <td className="px-4 py-3">
                <RiskBadge level={c.overall_risk_level} score={0} />
              </td>
              <td className="px-4 py-3">
                <span
                  className={cn(
                    "rounded-full px-2.5 py-0.5 text-[11px] font-medium capitalize",
                    statusColors[c.status] || "bg-border/40 text-muted",
                  )}
                >
                  {c.status}
                </span>
              </td>
              <td className="px-4 py-3 font-medium">{c.final_recommendation || "—"}</td>
              <td className="px-4 py-3">
                {c.human_decision ? (
                  <span
                    className={cn(
                      "rounded-full px-2.5 py-0.5 text-[11px] font-semibold uppercase",
                      c.human_decision === "APPROVE" && "bg-positive/10 text-positive",
                      c.human_decision === "REJECT" && "bg-negative/10 text-negative",
                      c.human_decision === "CONDITIONAL" && "bg-warning/10 text-warning",
                    )}
                  >
                    {c.human_decision}
                  </span>
                ) : (
                  <span className="text-muted">—</span>
                )}
              </td>
              <td className="px-4 py-3 text-xs text-muted">
                {c.created_at ? new Date(c.created_at).toLocaleDateString() : "—"}
              </td>
              <td className="px-4 py-3 text-right text-accent hover:text-accent/70">
                View →
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
