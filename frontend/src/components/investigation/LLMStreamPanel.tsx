import { useRef, useEffect } from "react"
import { BrainCircuit } from "lucide-react"

interface LLMStreamPanelProps {
  tokens: string
}

export default function LLMStreamPanel({ tokens }: LLMStreamPanelProps) {
  const scrollRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [tokens])

  if (!tokens) return null

  return (
    <div className="animate-fade-in rounded-md border border-border bg-surface p-3">
      <div className="mb-2 flex items-center gap-2 text-xs font-medium text-text">
        <BrainCircuit size={14} className="text-accent" />
        LLM Reasoning
      </div>
      <div
        ref={scrollRef}
        className="max-h-48 overflow-y-auto rounded bg-[#F8F7F4] p-3 font-mono text-xs leading-relaxed text-text-secondary whitespace-pre-wrap"
      >
        {tokens}
        <span className="ml-0.5 inline-block h-3.5 w-1.5 animate-pulse bg-accent" />
      </div>
    </div>
  )
}
