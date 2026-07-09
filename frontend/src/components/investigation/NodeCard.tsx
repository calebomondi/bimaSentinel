import type { NodeState } from "@/types/claim"
import { cn } from "@/lib/utils"

const nodeLabels: Record<string, string> = {
  run_vehicle: "Vehicle",
  run_policy: "Policy",
  run_customer: "Customer",
  run_document: "Document",
  run_police: "Police",
  run_damage: "Damage",
  run_fraud: "Fraud",
  run_risk_assessment: "Risk Assessment",
  run_recommendation: "Recommendation",
  run_communication: "Communication",
}

interface NodeCardProps {
  node: NodeState
  isActive: boolean
  onClick: () => void
}

export default function NodeCard({ node, isActive, onClick }: NodeCardProps) {
  const statusColor = {
    idle: "border-border bg-surface text-text-secondary",
    running: "border-accent bg-amber-50 text-text animate-pulse-amber",
    complete: "border-positive bg-green-50 text-positive",
  }[node.status]

  return (
    <button
      onClick={onClick}
      className={cn(
        "flex w-full flex-col items-center gap-0.5 rounded-md border px-2.5 py-2 text-center transition-all",
        "hover:shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-light/50",
        statusColor,
        isActive && "ring-2 ring-primary-light",
      )}
    >
      <span className="font-display text-xs font-semibold leading-tight">
        {nodeLabels[node.name] || node.name}
      </span>
      {node.level && (
        <span
          className={cn(
            "rounded-full px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-wider",
            node.level === "LOW" && "bg-positive/10 text-positive",
            node.level === "MEDIUM" && "bg-warning/10 text-warning",
            node.level === "HIGH" && "bg-orange-100 text-orange-700",
            node.level === "CRITICAL" && "bg-negative/10 text-negative",
          )}
        >
          {node.level}
        </span>
      )}
    </button>
  )
}
