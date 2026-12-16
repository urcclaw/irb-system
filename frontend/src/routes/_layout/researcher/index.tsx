import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, Link } from "@tanstack/react-router"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Alert, AlertDescription } from "@/components/ui/alert"
import {
  FolderOpen,
  FileText,
  Clock,
  CheckCircle,
  AlertTriangle,
  PlusCircle,
} from "lucide-react"
import useAuth from "@/hooks/useAuth"

export const Route = createFileRoute("/_layout/researcher/")({
  component: ResearcherDashboard,
  head: () => ({
    meta: [{ title: "Researcher Dashboard - IRB System" }],
  }),
})

function ResearcherDashboard() {
  const { user } = useAuth()

  const { data } = useSuspenseQuery({
    queryKey: ["protocols", "dashboard"],
    queryFn: async () => {
      const token = localStorage.getItem("access_token")
      const res = await fetch("/api/v1/protocols/?limit=100", {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (!res.ok) throw new Error("Failed to fetch protocols")
      return res.json()
    },
  })

  const protocols = Array.isArray(data?.data) ? data.data : []
  const count = data?.count ?? protocols.length

  const stats = {
    total: count,
    draft: protocols.filter((p: any) => p.status === "DRAFT").length,
    submitted: protocols.filter(
      (p: any) => p.status === "SUBMITTED" || p.status === "UNDER_REVIEW"
    ).length,
    approved: protocols.filter(
      (p: any) => p.status === "APPROVED" || p.status === "ACTIVE"
    ).length,
  }

  const now = new Date()
  const ninetyDays = new Date(now.getTime() + 90 * 24 * 60 * 60 * 1000)
  const expiring = protocols
    .filter(
      (p: any) =>
        p.expiry_date &&
        new Date(p.expiry_date) <= ninetyDays &&
        new Date(p.expiry_date) > now
    )
    .sort(
      (a: any, b: any) =>
        new Date(a.expiry_date).getTime() - new Date(b.expiry_date).getTime()
    )
    .slice(0, 3)

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            Researcher Dashboard
          </h1>
          <p className="text-muted-foreground">
            Welcome back, {user?.full_name || user?.email} 👋
          </p>
        </div>
        <Button asChild>
          <Link to="/researcher/submit">
            <PlusCircle className="mr-2 h-4 w-4" />
            Submit New Protocol
          </Link>
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total"
          value={stats.total}
          icon={FolderOpen}
          color="bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300"
        />
        <StatCard
          title="Draft"
          value={stats.draft}
          icon={FileText}
          color="bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300"
        />
        <StatCard
          title="Under Review"
          value={stats.submitted}
          icon={Clock}
          color="bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-300"
        />
        <StatCard
          title="Approved"
          value={stats.approved}
          icon={CheckCircle}
          color="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300"
        />
      </div>

      {expiring.length > 0 && (
        <Card>
          <CardContent className="p-6">
            <h3 className="flex items-center gap-2 font-semibold mb-4">
              <AlertTriangle className="h-5 w-5 text-yellow-600" />
              Expiring Soon (within 90 days)
            </h3>
            <div className="space-y-2">
              {expiring.map((p: any) => {
                const daysLeft = Math.ceil(
                  (new Date(p.expiry_date).getTime() - now.getTime()) /
                    (1000 * 60 * 60 * 24)
                )
                return (
                  <div
                    key={p.id}
                    className="flex items-center justify-between p-3 bg-muted/50 rounded-lg"
                  >
                    <div>
                      <p className="font-medium">
                        {p.irb_number || "No IRB Number"} - {p.title_th}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        Expires:{" "}
                        {new Date(p.expiry_date).toLocaleDateString("th-TH")}
                      </p>
                    </div>
                    <Badge
                      className={
                        daysLeft <= 30
                          ? "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300"
                          : "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300"
                      }
                    >
                      {daysLeft} days
                    </Badge>
                  </div>
                )
              })}
            </div>
          </CardContent>
        </Card>
      )}

      {protocols.length === 0 && (
        <Alert>
          <AlertDescription>
            No protocols yet.{" "}
            <Link to="/researcher/submit" className="underline font-medium">
              Submit your first protocol
            </Link>
          </AlertDescription>
        </Alert>
      )}
    </div>
  )
}

function StatCard({ title, value, icon: Icon, color }: any) {
  return (
    <Card>
      <CardContent className="flex items-center gap-4 p-6">
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="h-6 w-6" />
        </div>
        <div>
          <p className="text-sm text-muted-foreground">{title}</p>
          <p className="text-2xl font-bold">{value}</p>
        </div>
      </CardContent>
    </Card>
  )
}
