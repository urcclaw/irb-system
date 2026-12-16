import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { useRef, useState } from "react"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Label } from "@/components/ui/label"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { PlusCircle, Trash2, FileText, Download } from "lucide-react"
import { toast } from "sonner"
import { DatePicker } from "@/components/DatePicker"

export const Route = createFileRoute("/_layout/researcher/gcp-certificates")({
  component: GcpCertificates,
  head: () => ({ meta: [{ title: "GCP Certificates - IRB System" }] }),
})

function getAuthHeaders() {
  return { Authorization: `Bearer ${localStorage.getItem("access_token")}` }
}

function GcpCertificates() {
  const queryClient = useQueryClient()
  const [open, setOpen] = useState(false)
  const [certType, setCertType] = useState("GCP")
  const [issuedDate, setIssuedDate] = useState("")
  const [expiryDate, setExpiryDate] = useState("")
  const fileRef = useRef<HTMLInputElement>(null)

  const { data, isLoading } = useQuery({
    queryKey: ["gcp-certificates"],
    queryFn: async () => {
      const res = await fetch("/api/v1/users/me/gcp-certificates", {
        headers: getAuthHeaders(),
      })
      if (!res.ok) throw new Error("Failed")
      return res.json()
    },
  })

  const deleteMut = useMutation({
    mutationFn: async (id: string) => {
      const res = await fetch(`/api/v1/users/me/gcp-certificates/${id}`, {
        method: "DELETE",
        headers: getAuthHeaders(),
      })
      if (!res.ok) throw new Error("Failed")
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["gcp-certificates"] })
      toast.success("ลบใบรับรองแล้ว")
    },
    onError: () => toast.error("ลบไม่สำเร็จ"),
  })

  const uploadMut = useMutation({
    mutationFn: async () => {
      const file = fileRef.current?.files?.[0]
      if (!file) throw new Error("No file")
      const form = new FormData()
      form.append("certificate_type", certType)
      if (issuedDate) form.append("issued_date", issuedDate)
      if (expiryDate) form.append("expiry_date", expiryDate)
      form.append("file", file)
      const res = await fetch("/api/v1/users/me/gcp-certificates", {
        method: "POST",
        headers: getAuthHeaders(),
        body: form,
      })
      if (!res.ok) throw new Error("Upload failed")
      return res.json()
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["gcp-certificates"] })
      toast.success("อัปโหลดสำเร็จ")
      setOpen(false)
      if (fileRef.current) fileRef.current.value = ""
    },
    onError: (e: any) => toast.error(e.message || "อัปโหลดไม่สำเร็จ"),
  })

  
  async function downloadCert(id: string, filename: string) {
    const res = await fetch(`/api/v1/users/me/gcp-certificates/${id}/download`, {
      headers: getAuthHeaders(),
    })
    if (!res.ok) {
      toast.error("ดาวน์โหลดไม่สำเร็จ")
      return
    }
    const blob = await res.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = filename || "certificate.pdf"
    document.body.appendChild(a)
    a.click()
    a.remove()
    window.URL.revokeObjectURL(url)
    toast.success("ดาวน์โหลดแล้ว")
  }

  const certs = Array.isArray(data?.data) ? data.data : []

  function statusOf(expiry?: string | null) {
    if (!expiry) return { label: "ไม่ระบุ", cls: "bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-300" }
    const now = new Date()
    const exp = new Date(expiry)
    const days = Math.ceil((exp.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
    if (days < 0) return { label: "หมดอายุ", cls: "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300" }
    if (days <= 90) return { label: `ใกล้หมด (${days} วัน)`, cls: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300" }
    return { label: "ยังใช้ได้", cls: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300" }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">GCP Certificates</h1>
          <p className="text-muted-foreground">จัดการใบรับรอง GCP ของคุณ</p>
        </div>
        <Dialog open={open} onOpenChange={setOpen}>
          <DialogTrigger asChild>
            <Button><PlusCircle className="mr-2 h-4 w-4" />อัปโหลด</Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader><DialogTitle>อัปโหลดใบรับรอง</DialogTitle></DialogHeader>
            <div className="space-y-4 pt-2">
              <div>
                <Label>ประเภท</Label>
                <Select value={certType} onValueChange={setCertType}>
                  <SelectTrigger><SelectValue /></SelectTrigger>
                  <SelectContent>
                    <SelectItem value="GCP">GCP</SelectItem>
                    <SelectItem value="HST">Human Subjects Training</SelectItem>
                    <SelectItem value="OTHER">อื่นๆ</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label>วันที่ออก</Label>
                <DatePicker value={issuedDate} onChange={(v) => setIssuedDate(v || "")} />
              </div>
              <div>
                <Label>วันหมดอายุ</Label>
                <DatePicker value={expiryDate} onChange={(v) => setExpiryDate(v || "")} />
              </div>
              <div>
                <Label>ไฟล์ (PDF)</Label>
                <Input type="file" ref={fileRef} accept=".pdf" />
              </div>
              <Button className="w-full" onClick={() => uploadMut.mutate()} disabled={uploadMut.isPending}>
                {uploadMut.isPending ? "กำลังอัปโหลด..." : "อัปโหลด"}
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      {isLoading ? (
        <p className="text-muted-foreground">กำลังโหลด...</p>
      ) : certs.length === 0 ? (
        <Card>
          <CardContent className="p-12 text-center text-muted-foreground">
            <FileText className="mx-auto h-12 w-12 mb-4 opacity-50" />
            <p>ยังไม่มีใบรับรอง</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {certs.map((c: any) => {
            const st = statusOf(c.expiry_date)
            return (
              <Card key={c.id}>
                <CardContent className="p-6 space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <FileText className="h-5 w-5 text-muted-foreground" />
                      <span className="font-semibold">{c.certificate_type}</span>
                    </div>
                    <Badge className={st.cls}>{st.label}</Badge>
                  </div>
                  <div className="text-sm text-muted-foreground space-y-1">
                    <p>ไฟล์: {c.original_filename}</p>
                    {c.issued_date && <p>ออก: {new Date(c.issued_date).toLocaleDateString("th-TH")}</p>}
                    {c.expiry_date && <p>หมดอายุ: {new Date(c.expiry_date).toLocaleDateString("th-TH")}</p>}
                  </div>
                  <div className="flex justify-end gap-2 pt-2">
                    <Button variant="ghost" size="sm" onClick={() => downloadCert(c.id, c.original_filename)}>
                      <Download className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="sm" onClick={() => deleteMut.mutate(c.id)} disabled={deleteMut.isPending}>
                      <Trash2 className="h-4 w-4 text-red-500" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}
