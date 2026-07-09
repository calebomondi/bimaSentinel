import { Link, useLocation } from "react-router-dom"
import { Shield, FileText, LayoutDashboard } from "lucide-react"

const navLinks = [
  { to: "/", label: "Submit Claim", icon: FileText },
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
]

export default function Header() {
  const location = useLocation()

  return (
    <header className="border-b border-border bg-surface">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-6">
        <Link to="/" className="flex items-center gap-2.5 no-underline">
          <Shield size={24} className="text-primary" />
          <span className="font-display text-xl font-semibold text-primary tracking-tight">
            BimaSentinel
          </span>
        </Link>

        <nav className="flex items-center gap-1">
          {navLinks.map((link) => {
            const Icon = link.icon
            const active = location.pathname === link.to
            return (
              <Link
                key={link.to}
                to={link.to}
                className={`flex items-center gap-1.5 rounded-md px-3 py-2 text-sm font-medium no-underline transition-colors ${
                  active
                    ? "bg-primary text-white"
                    : "text-text-secondary hover:bg-border/40 hover:text-text"
                }`}
              >
                <Icon size={16} />
                {link.label}
              </Link>
            )
          })}
        </nav>
      </div>
    </header>
  )
}
