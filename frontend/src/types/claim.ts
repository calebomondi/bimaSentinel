export interface ClaimCreate {
  vehicle_registration: string
  customer_id: string
  policy_number: string
  documents_submitted: string[]
  police_report_number: string
  incident_date: string
  damage_description: string
  claim_amount: number
  customer_name: string
  customer_email: string
  customer_phone: string
}

export interface ClaimResponse {
  id: string
  status: string
  vehicle_registration: string
  customer_id: string
  policy_number: string
  incident_date: string
  claim_amount: number
  customer_name: string
  customer_email: string
  customer_phone: string
  overall_risk_score: number
  overall_risk_level: string
  final_recommendation: string
  recommendation_category: string
  rationale: string
  settlement_amount: number
  breakdown: Record<string, { score: number; level: string }>
  findings: string[]
  evidence: Record<string, unknown>[]
  human_decision: string | null
  human_decision_notes: string
  created_at: string
  updated_at: string
  email_subject: string
  email_body: string
  sms_body: string
  send_sms: boolean
  send_email: boolean
  channels: string[]
  conditions: string[]
  actions: string[]
}

export interface ClaimSummary {
  id: string
  status: string
  customer_name: string
  vehicle_registration: string
  overall_risk_level: string
  final_recommendation: string
  recommendation_category: string
  settlement_amount: number
  human_decision: string | null
  created_at: string
}

export interface SSEEvent {
  event: string
  data: Record<string, unknown>
}

export interface NodeState {
  name: string
  status: "idle" | "running" | "complete"
  score?: number
  level?: string
  toolCalls: ToolCall[]
}

export interface ToolCall {
  tool: string
  status: "running" | "complete"
  input?: string
  output?: string
}

export interface InvestigationState {
  nodes: Record<string, NodeState>
  activeToolCall: ToolCall | null
  llmTokens: string
  complete: boolean
  error: string | null
  recommendation: ClaimResponse | null
}

export interface CustomerInfo {
  customer_id: string
  full_name: string
  phone: string
  email: string
  id_number: string
  kyc_verified: boolean
  vehicles: Array<{
    registration: string
    make: string
    model: string
    year: number
  }>
  policies: Array<{
    policy_number: string
    type: string
    insurance_company: string
    vehicle_registration: string
    status: string
  }>
}

export interface DecisionBody {
  decision: "APPROVE" | "REJECT" | "CONDITIONAL"
  notes: string
}
