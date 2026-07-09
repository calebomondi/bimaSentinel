import type { InvestigationState } from "@/types/claim"
import { ArrowDown, GitFork } from "lucide-react"
import NodeCard from "./NodeCard"

interface AgentFlowProps {
  state: InvestigationState
  activeNode: string | null
  onNodeClick: (name: string) => void
}

export default function AgentFlow({ state, activeNode, onNodeClick }: AgentFlowProps) {
  const domainNodes = ["run_vehicle", "run_policy", "run_customer", "run_document", "run_police", "run_damage", "run_fraud"]
  const pipelineNodes = ["run_risk_assessment", "run_recommendation", "run_communication"]

  return (
    <div className="flex flex-col items-center gap-2">
      {/* Parallel domain agents */}
      <div className="flex items-start gap-3">
        {domainNodes.map((name) => (
          <div key={name} className="flex w-24 flex-col items-center">
            <NodeCard
              node={state.nodes[name]}
              isActive={activeNode === name}
              onClick={() => onNodeClick(name)}
            />
          </div>
        ))}
      </div>

      {/* Fan-in arrows */}
      <div className="flex items-center gap-1 text-muted">
        <GitFork size={14} className="rotate-180" />
        <ArrowDown size={14} />
      </div>

      {/* Sequential pipeline */}
      <div className="flex items-center gap-3">
        {pipelineNodes.map((name, i) => (
          <>
            {i > 0 && <ArrowDown size={16} className="text-muted -ml-2 -mr-2" />}
            <div key={name} className="flex w-32 flex-col items-center">
              <NodeCard
                node={state.nodes[name]}
                isActive={activeNode === name}
                onClick={() => onNodeClick(name)}
              />
            </div>
          </>
        ))}
      </div>
    </div>
  )
}
