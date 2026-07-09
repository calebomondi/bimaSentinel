import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { Loader2, Send } from "lucide-react"
import type { ClaimCreate } from "@/types/claim"
import { createClaim, startInvestigation } from "@/lib/api"
import ImageUpload from "./ImageUpload"

export default function ClaimForm() {
  const navigate = useNavigate()
  const [submitting, setSubmitting] = useState(false)
  const [files, setFiles] = useState<File[]>([])

  const [form, setForm] = useState<ClaimCreate>({
    vehicle_registration: "",
    customer_id: "",
    policy_number: "",
    documents_submitted: [],
    police_report_number: "",
    incident_date: "",
    damage_description: "",
    claim_amount: 0,
    customer_name: "",
    customer_email: "",
    customer_phone: "",
  })

  function update(field: keyof ClaimCreate, value: string | number) {
    setForm((prev) => ({ ...prev, [field]: value }))
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setSubmitting(true)
    try {
      const claim = await createClaim(form)

      // Upload files
      const docTypes = ["police_abstract", "p50_form", "id_card", "damage_photo"]
      for (let i = 0; i < files.length; i++) {
        const dt = i < docTypes.length ? docTypes[i] : "other"
        await fetch(`/api/claims/${claim.id}/documents`, {
          method: "POST",
          body: (() => {
            const fd = new FormData()
            fd.append("file", files[i])
            fd.append("doc_type", dt)
            return fd
          })(),
        })
      }

      await startInvestigation(claim.id)
      navigate(`/claims/${claim.id}`)
    } catch (e) {
      alert(e instanceof Error ? e.message : "Failed to submit claim")
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="mb-4 font-display text-lg font-semibold">Vehicle & Policy</h2>
        <div className="grid grid-cols-2 gap-4">
          <Field label="Vehicle Registration" value={form.vehicle_registration} onChange={(v) => update("vehicle_registration", v)} placeholder="KCA 123T" />
          <Field label="Policy Number" value={form.policy_number} onChange={(v) => update("policy_number", v)} placeholder="POL-2024-..." />
          <Field label="Customer ID" value={form.customer_id} onChange={(v) => update("customer_id", v)} placeholder="CUST-001" />
          <Field label="Police Report No." value={form.police_report_number} onChange={(v) => update("police_report_number", v)} placeholder="OB/XX/2024" />
          <Field label="Incident Date" value={form.incident_date} onChange={(v) => update("incident_date", v)} type="date" />
          <Field label="Claim Amount (KES)" value={form.claim_amount || ""} onChange={(v) => update("claim_amount", v ? Number(v) : 0)} type="number" placeholder="250,000" />
        </div>
      </div>

      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="mb-4 font-display text-lg font-semibold">Personal Details</h2>
        <div className="grid grid-cols-3 gap-4">
          <Field label="Full Name" value={form.customer_name} onChange={(v) => update("customer_name", v)} placeholder="John Doe" />
          <Field label="Email" value={form.customer_email} onChange={(v) => update("customer_email", v)} type="email" placeholder="john@example.com" />
          <Field label="Phone" value={form.customer_phone} onChange={(v) => update("customer_phone", v)} type="tel" placeholder="+254 7XX XXX XXX" />
        </div>
      </div>

      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="mb-4 font-display text-lg font-semibold">Incident Details</h2>
        <textarea
          value={form.damage_description}
          onChange={(e) => update("damage_description", e.target.value)}
          placeholder="Describe the incident — what happened, when, where, and the extent of damage..."
          className="w-full resize-none rounded-md border border-border bg-[#F8F7F4] p-3 text-sm text-text outline-none focus:border-primary-light focus:ring-1 focus:ring-primary-light"
          rows={4}
        />
      </div>

      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="mb-4 font-display text-lg font-semibold">Upload Documents</h2>
        <ImageUpload files={files} onChange={setFiles} />
      </div>

      <button
        type="submit"
        disabled={submitting || !form.vehicle_registration || !form.policy_number || !form.customer_id}
        className="flex w-full items-center justify-center gap-2 rounded-lg bg-primary px-6 py-3 font-display text-base font-semibold text-white transition-colors hover:bg-primary-light disabled:opacity-50"
      >
        {submitting ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
        {submitting ? "Submitting..." : "Submit Claim"}
      </button>
    </form>
  )
}

function Field({
  label, value, onChange, placeholder, type = "text",
}: {
  label: string; value: string | number; onChange: (v: string) => void; placeholder?: string; type?: string
}) {
  return (
    <label className="flex flex-col gap-1">
      <span className="text-xs font-medium text-muted uppercase tracking-wider">{label}</span>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="rounded-md border border-border bg-[#F8F7F4] px-3 py-2 text-sm text-text outline-none focus:border-primary-light focus:ring-1 focus:ring-primary-light"
      />
    </label>
  )
}
