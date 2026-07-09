import { useState, useEffect, useRef, useCallback } from "react"
import type { InvestigationState, NodeState, ToolCall, SSEEvent } from "@/types/claim"

const NODE_NAMES = [
  "run_vehicle",
  "run_policy",
  "run_customer",
  "run_document",
  "run_police",
  "run_damage",
  "run_fraud",
  "run_risk_assessment",
  "run_recommendation",
  "run_communication",
]

function initialState(): InvestigationState {
  const nodes: Record<string, NodeState> = {}
  for (const name of NODE_NAMES) {
    nodes[name] = { name, status: "idle", toolCalls: [] }
  }
  return { nodes, activeToolCall: null, llmTokens: "", complete: false, error: null, recommendation: null }
}

export function useSSE(url: string | null, claimId?: string) {
  const [state, setState] = useState<InvestigationState>(initialState)
  const esRef = useRef<EventSource | null>(null)
  const nodeStackRef = useRef<string[]>([])
  const stateRef = useRef(state)
  stateRef.current = state

  const storageKey = claimId ? `investigation_state_${claimId}` : null

  // Persist state to sessionStorage on every update
  useEffect(() => {
    if (storageKey && state.complete) {
      sessionStorage.setItem(storageKey, JSON.stringify(state))
    }
  }, [state, storageKey])

  const reset = useCallback(() => {
    if (esRef.current) {
      esRef.current.close()
      esRef.current = null
    }
    if (storageKey) {
      sessionStorage.removeItem(storageKey)
    }
    nodeStackRef.current = []
    setState(initialState())
  }, [storageKey])

  useEffect(() => {
    // Restore completed state from sessionStorage
    if (storageKey) {
      const saved = sessionStorage.getItem(storageKey)
      if (saved) {
        try {
          const parsed = JSON.parse(saved) as InvestigationState
          if (parsed.complete) {
            setState(parsed)
            return // skip SSE — already complete
          }
        } catch {
          // ignore corrupt data
        }
      }
    }

    if (!url) return

    const es = new EventSource(url)
    esRef.current = es

    es.onmessage = (msg) => {
      try {
        const parsed: SSEEvent = JSON.parse(msg.data)
        const { event, data } = parsed

        setState((prev) => {
          const next = structuredClone(prev)

          if (event === "node_start") {
            const name = data.node as string
            if (NODE_NAMES.includes(name)) {
              nodeStackRef.current.push(name)
            }
            if (next.nodes[name]) {
              next.nodes[name].status = "running"
            }
          } else if (event === "node_end") {
            const name = data.node as string
            if (NODE_NAMES.includes(name)) {
              const idx = nodeStackRef.current.lastIndexOf(name)
              if (idx >= 0) {
                nodeStackRef.current.splice(idx, 1)
              }
            }
            if (next.nodes[name]) {
              next.nodes[name].status = "complete"
            }
          } else if (event === "tool_start") {
            const toolName = data.tool as string
            const nodeName = (data.node as string) || nodeStackRef.current[nodeStackRef.current.length - 1] || ""
            const tc: ToolCall = {
              tool: toolName,
              status: "running",
              input: JSON.stringify(data.input, null, 2),
            }
            if (next.nodes[nodeName]) {
              next.nodes[nodeName].toolCalls.push(tc)
            }
            next.activeToolCall = tc
          } else if (event === "tool_end") {
            const toolName = data.tool as string
            for (const n of Object.values(next.nodes)) {
              const tc = n.toolCalls.find((t) => t.tool === toolName && t.status === "running")
              if (tc) {
                tc.status = "complete"
                tc.output = JSON.stringify(data.output, null, 2)
                break
              }
            }
            next.activeToolCall = null
          } else if (event === "llm_token") {
            next.llmTokens += (data.token as string) || ""
          } else if (event === "complete") {
            next.complete = true
            es.close()
          } else if (event === "error") {
            next.error = (data.error as string) || "Unknown error"
            next.complete = true
            es.close()
          }

          return next
        })
      } catch {
        // skip malformed lines
      }
    }

    es.onerror = () => {
      setState((prev) => ({ ...prev, error: "Connection lost", complete: true }))
      es.close()
    }

    return () => {
      es.close()
      esRef.current = null
    }
  }, [url, storageKey])

  return { state, reset }
}
