import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, useNavigate } from "@tanstack/react-router"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { ArrowLeft, FileText, Users } from "lucide-react"

export const Route = createFileRoute("/_layout/researcher/protocols/$protocolId")({
  component: ProtocolDetail,
  head: () => ({ meta: [{ title: "Protocol Detail - IRB System" }] }),
})

const STATUS_COLORS: Record<string, string> = {
  DRAFT: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300",
  SUBMITTED: "bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-300",
  UNDER_REVIEW: "bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-300",
  REVISION_REQUIRED: "bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-300",
  APPROVED: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300",
  ACTIVE: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300",
  REJECTED: "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300",
}

function getAuthHeaders() {
  return { Authorization: `Bearer ${localStorage.getItem("access_token")}` }
}

function ProtocolDetail() {
  const { protocolId } = Route.useParams()
  const navigate = useNavigate()

  const { data: protocol } = useSuspenseQuery({
    queryKey: ["protocol", protocolId],
    queryFn: async () => {
      const res = await fetch(`/api/v1/protocols/${protocolId}`, {
        headers: getAuthHeaders(),
      })
      if (!res.ok) throw new Error("Failed")
      return res.json()
    },
  })

  const { data: team } = useSuspenseQuery({
    queryKey: ["protocol-team", protocolId],
    queryFn: async () => {
      const res = await fetch(`/api/v1/protocols/${protocolId}/team`, {
        headers: getAuthHeaders(),
      })
      if (!res.ok) return { data: [] }
      return res.json()
    },
  })

  const members = Array.isArray(team?.data) ? team.data : []

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="sm" onClick={() => navigate({ to: "/researcher/protocols" })}>
          <ArrowLeft className="mr-2 h-4 w-4" />
          กลับ
        </Button>
        <Badge className={STATUS_COLORS[protocol.status] || "bg-gray-100 text-gray-800"}>
          {protocol.status}
        </Badge>
      </div>

      <div>
        <h1 className="text-2xl font-bold tracking-tight">{protocol.title_th}</h1>
        <p className="text-muted-foreground">{protocol.title_en}</p>
      </div>

      <Card>
        <CardHeader><CardTitle className="flex items-center gap-2"><FileText className="h-5 w-5" />ข้อมูลโครงการ</CardTitle></CardHeader>
        <CardContent className="space-y-2 text-sm">
          <InfoRow label="เลข IRB" value={protocol.irb_number || "-"} />
          <InfoRow label="Sponsor" value={protocol.sponsor || "-"} />
          <InfoRow label="วิทยานิพนธ์" value={protocol.is_thesis ? "ใช่" : "ไม่ใช่"} />
          <InfoRow label="ความถี่รายงาน" value={`ทุก ${protocol.report_frequency_months} เดือน`} />
          <InfoRow label="สร้างเมื่อ" value={new Date(protocol.created_at).toLocaleDateString("th-TH")} />
          {protocol.expiry_date && <InfoRow label="หมดอายุ" value={new Date(protocol.expiry_date).toLocaleDateString("th-TH")} />}
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="flex items-center gap-2"><Users className="h-5 w-5" />ทีมวิจัย ({members.length})</CardTitle></CardHeader>
        <CardContent>
          {members.length === 0 ? (
            <p className="text-sm text-muted-foreground">ยังไม่มีสมาชิกทีม</p>
          ) : (
            <div className="space-y-2">
              {members.map((m: any) => (
                <div key={m.id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                  <span className="text-sm">{m.user_id}</span>
                  <Badge variant="secondary">{m.role}</Badge>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between border-b border-border/50 pb-2">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium">{value}</span>
    </div>
  )
}
