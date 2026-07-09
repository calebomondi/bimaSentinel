import { useEffect, useState } from "react"
import { dashboardClaims } from "@/lib/api"
import type { ClaimSummary } from "@/types/claim"
import ClaimsTable from "@/components/dashboard/ClaimsTable"
import { Loader2, RefreshCw } from "lucide-react"

export default function Dashboard() {
  const [claims, setClaims] = useState<ClaimSummary[]>([])
  const [loading, setLoading] = useState(true)

  async function load() {
    setLoading(true)
    try {
      const data = await dashboardClaims()
      setClaims(data)
    } catch {
      // ignore
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  return (
    <div className="animate-fade-in">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-display text-3xl font-bold text-primary">Claims Dashboard</h1>
          <p className="mt-1 text-sm text-text-secondary">
            {claims.length} claim{claims.length !== 1 ? "s" : ""} on record
          </p>
        </div>
        <button
          onClick={load}
          disabled={loading}
          className="flex items-center gap-1.5 rounded-md border border-border bg-surface px-3 py-2 text-sm font-medium text-text-secondary transition-colors hover:bg-border/40 disabled:opacity-50"
        >
          <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
          Refresh
        </button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-16">
          <Loader2 size={24} className="animate-spin text-muted" />
        </div>
      ) : (
        <ClaimsTable claims={claims} />
      )}
    </div>
  )
}
