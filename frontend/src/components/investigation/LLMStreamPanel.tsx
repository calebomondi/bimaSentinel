import { useRef, useEffect } from "react"
import { BrainCircuit } from "lucide-react"

function cleanTokens(raw: string): string {
  return raw
    // remove code blocks (```...```)
    .replace(/```[\s\S]*?```/g, "")
    // remove inline code
    .replace(/`([^`]+)`/g, "$1")
    // remove bold **text** and __text__
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/__([^_]+)__/g, "$1")
    // remove italic *text* and _text_ (single, not double)
    .replace(/(?<!\*)\*([^*]+)\*(?!\*)/g, "$1")
    .replace(/(?<!_)_([^_]+)_(?!_)/g, "$1")
    // remove headings ##, ### etc
    .replace(/^#{1,6}\s+/gm, "")
    // remove horizontal rules
    .replace(/^---+$/gm, "")
    // convert bullet dashes to bullets
    .replace(/^\s*-\s+/gm, "• ")
    // collapse multiple blank lines
    .replace(/\n{3,}/g, "\n\n")
    .trim()
}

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

  const displayText = cleanTokens(tokens)

  return (
    <div className="animate-fade-in rounded-md border border-border bg-surface p-3">
      <div className="mb-2 flex items-center gap-2 text-xs font-medium text-text">
        <BrainCircuit size={14} className="text-accent" />
        LLM Reasoning
      </div>
      <div
        ref={scrollRef}
        className="max-h-48 overflow-y-auto rounded bg-[#F8F7F4] p-3 text-xs leading-relaxed text-text-secondary whitespace-pre-wrap"
      >
        {displayText}
        <span className="ml-0.5 inline-block h-3.5 w-1.5 animate-pulse bg-accent" />
      </div>
    </div>
  )
}
