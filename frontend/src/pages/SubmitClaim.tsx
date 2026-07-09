import ClaimForm from "@/components/claim-form/ClaimForm"

export default function SubmitClaim() {
  return (
    <div className="animate-fade-in mx-auto max-w-2xl">
      <div className="mb-6 text-center">
        <h1 className="font-display text-3xl font-bold text-primary">Submit a Claim</h1>
        <p className="mt-1 text-sm text-text-secondary">
          Enter the claim details below. The AI agent will investigate every aspect automatically.
        </p>
      </div>
      <ClaimForm />
    </div>
  )
}
