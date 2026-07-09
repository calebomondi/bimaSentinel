import { MessageSquare, ExternalLink } from "lucide-react"

interface SMSPreviewProps {
  smsBody: string
  sendSms: boolean
  phone: string
}

export default function SMSPreview({ smsBody, sendSms, phone }: SMSPreviewProps) {
  if (!sendSms && !smsBody) return null

  return (
    <div className="animate-slide-in rounded-lg border-2 border-accent/20 bg-amber-50/30 p-4">
      <div className="mb-2 flex items-center gap-2">
        <MessageSquare size={18} className="text-accent" />
        <span className="font-display text-base font-semibold">Customer Communication</span>
        <span className="ml-auto flex items-center gap-1 rounded-full bg-accent/10 px-2 py-0.5 text-[10px] font-medium text-accent">
          <ExternalLink size={10} />
          AT Gateway
        </span>
      </div>

      {sendSms && smsBody && (
        <div className="mb-2">
          <div className="mb-1 text-xs font-medium text-muted uppercase tracking-wider">
            SMS — {phone}
          </div>
          <div className="rounded-md border border-border bg-surface p-3 text-sm leading-relaxed text-text-secondary">
            {smsBody}
          </div>
          <div className="mt-1 text-[10px] text-muted flex items-center gap-1">
            <span className="inline-block h-1.5 w-1.5 rounded-full bg-positive" />
            Dispatched via Africastalking SMS API
          </div>
        </div>
      )}

      {sendSms && !smsBody && (
        <div className="rounded-md border border-dashed border-border bg-surface/50 p-3 text-center text-xs text-muted">
          SMS channel selected — awaiting content from agent
        </div>
      )}

      <div className="mt-2 rounded-md bg-amber-50 p-2 text-[10px] leading-relaxed text-muted">
        <strong>USSD (coming soon):</strong> Claimants will check claim status via
        <code className="ml-1 rounded bg-surface px-1 py-0.5 font-mono text-accent">*384*#{phone.slice(-4)}#</code>
      </div>
    </div>
  )
}
