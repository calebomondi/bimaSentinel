import type { InvestigationState } from "@/types/claim"
import { ArrowDown, GitFork } from "lucide-react"
import NodeCard from "./NodeCard"

interface AgentFlowProps {
  state: InvestigationState
  activeNode: string | null
  onNodeClick: (name: string) => void
}

const domainNodes = ["run_vehicle", "run_policy", "run_customer", "run_document", "run_police", "run_damage", "run_fraud"]

const pipelineNodes = ["run_risk_assessment", "run_recommendation", "run_communication"]

export default function AgentFlow({ state, activeNode, onNodeClick }: AgentFlowProps) {
  return (
    <div className="flex flex-col items-center gap-1">
      {/* Domain agents in a compact grid */}
      <div className="grid grid-cols-4 gap-2">
        {domainNodes.map((name) => (
          <div key={name} className="flex flex-col items-center">
            <NodeCard
              node={state.nodes[name]}
              isActive={activeNode === name}
              onClick={() => onNodeClick(name)}
            />
          </div>
        ))}
      </div>

      {/* Fan-in arrow */}
      <div className="flex items-center justify-center py-1 text-muted">
        <ArrowDown size={14} />
      </div>
      <div className="flex items-center gap-1 text-muted">
        <GitFork size={12} className="rotate-180" />
        <span className="text-[10px]">Fan-in</span>
      </div>

      {/* Pipeline nodes */}
      <div className="flex items-center gap-2">
        {pipelineNodes.map((name, i) => (
          <div key={name} className="flex items-center gap-2">
            {i > 0 && <ArrowDown size={14} className="text-muted" />}
            <NodeCard
              node={state.nodes[name]}
              isActive={activeNode === name}
              onClick={() => onNodeClick(name)}
            />
          </div>
        ))}
      </div>
    </div>
  )
}
