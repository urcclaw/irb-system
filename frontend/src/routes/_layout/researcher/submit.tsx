import { createFileRoute, useNavigate } from "@tanstack/react-router"
import { useEffect, useState } from "react"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Badge } from "@/components/ui/badge"
import { Checkbox } from "@/components/ui/checkbox"
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select"
import { toast } from "sonner"
import { Check, ChevronLeft, ChevronRight, Save } from "lucide-react"

export const Route = createFileRoute("/_layout/researcher/submit")({
  component: SubmitForm,
  head: () => ({ meta: [{ title: "Submit Protocol - IRB System" }] }),
})

const STEPS = [
  "ข้อมูลโครงการ", "ผู้วิจัยหลัก (PI)", "โครงร่างวิจัย",
  "อาสาสมัคร", "DSMB", "เอกสารแนบ",
]
const DRAFT_KEY = "irb_submit_draft"

function getAuthHeaders() {
  return { Authorization: `Bearer ${localStorage.getItem("access_token")}` }
}

function SubmitForm() {
  const navigate = useNavigate()
  const [step, setStep] = useState(0)
  const [protocolId, setProtocolId] = useState<string | null>(null)
  const [f, setF] = useState(() => {
    const saved = localStorage.getItem(DRAFT_KEY)
    return saved ? JSON.parse(saved) : {
      title_th: "", title_en: "", sponsor: "", is_thesis: false, report_frequency_months: "12",
      pi_name: "", pi_degree: "", pi_institution: "", pi_last_name_en: "", pi_email: "", pi_phone: "",
      research_design: "", methods: "", duration_months: "", research_site: "", clinical_trial: false,
      subject_types: "", recruitment: "", consent: "", subject_count: "", incentives: "",
      dsmb: "NO",
      docs: { full_protocol: false, consent_form: false, questionnaire: false, pi_cv: false },
    }
  })

  const set = (k: string, v: any) => setF((p: any) => ({ ...p, [k]: v }))

  // Auto-save ทุก 30 วินาที
  useEffect(() => {
    const t = setInterval(() => {
      localStorage.setItem(DRAFT_KEY, JSON.stringify(f))
      if (protocolId) {
        fetch(`/api/v1/protocols/${protocolId}/save-draft`, {
          method: "PATCH",
          headers: { ...getAuthHeaders(), "Content-Type": "application/json" },
          body: JSON.stringify({ title_th: f.title_th, title_en: f.title_en, sponsor: f.sponsor }),
        }).catch(() => {})
      }
    }, 30000)
    return () => clearInterval(t)
  }, [f, protocolId])

  function validateStep(): string | null {
    if (step === 0 && !f.title_th.trim()) return "กรุณากรอกชื่อโครงการ (TH)"
    if (step === 1) {
      if (!f.pi_last_name_en.trim()) return "กรุณากรอกนามสกุลอังกฤษ (PI)"
      if (!/^[A-Za-z]+$/.test(f.pi_last_name_en)) return "นามสกุลอังกฤษต้องเป็น a-z เท่านั้น"
    }
    if (step === 5) {
      if (!f.docs.full_protocol || !f.docs.consent_form || !f.docs.questionnaire || !f.docs.pi_cv)
        return "เอกสาร 6.1-6.4 เป็นเอกสารบังคับ"
    }
    return null
  }

  function next() {
    const err = validateStep()
    if (err) return toast.error(err)
    localStorage.setItem(DRAFT_KEY, JSON.stringify(f))
    setStep((prev: number) => Math.min(prev + 1, 5))
  }

  async function submit() {
    const err = validateStep()
    if (err) return toast.error(err)
    try {
      let id = protocolId
      if (!id) {
        const res = await fetch("/api/v1/protocols/", {
          method: "POST",
          headers: { ...getAuthHeaders(), "Content-Type": "application/json" },
          body: JSON.stringify({
            title_th: f.title_th, title_en: f.title_en, sponsor: f.sponsor,
            is_thesis: f.is_thesis, report_frequency_months: Number(f.report_frequency_months),
          }),
        })
        if (!res.ok) throw new Error("สร้างโครงการไม่สำเร็จ")
        id = (await res.json()).id
        setProtocolId(id)
      }
      const res2 = await fetch(`/api/v1/protocols/${id}/submit`, {
        method: "POST", headers: getAuthHeaders(),
      })
      if (!res2.ok) throw new Error("ยื่นโครงการไม่สำเร็จ")
      localStorage.removeItem(DRAFT_KEY)
      toast.success("ยื่นโครงการสำเร็จ")
      navigate({ to: "/researcher/protocols/$protocolId", params: { protocolId: id! } })
    } catch (e: any) {
      toast.error(e.message || "เกิดข้อผิดพลาด")
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">ยื่นโครงการใหม่</h1>
        <p className="text-muted-foreground">ขั้นตอนที่ {step + 1} จาก 6: {STEPS[step]}</p>
      </div>

      {/* Stepper */}
      <div className="flex items-center gap-1">
        {STEPS.map((_, i) => (
          <div key={i} className="flex items-center">
            <div className={`flex items-center justify-center w-8 h-8 rounded-full text-xs font-bold ${
              i < step ? "bg-green-500 text-white" : i === step ? "bg-primary text-primary-foreground" : "bg-muted text-muted-foreground"
            }`}>
              {i < step ? <Check className="h-4 w-4" /> : i + 1}
            </div>
            {i < 5 && <div className={`w-8 h-0.5 ${i < step ? "bg-green-500" : "bg-muted"}`} />}
          </div>
        ))}
      </div>

      <Card>
        <CardContent className="p-6 space-y-4">
          {step === 0 && (<>
            <Field label="ชื่อโครงการ (TH) *" value={f.title_th} onChange={(v: string) => set("title_th", v)} />
            <Field label="ชื่อโครงการ (EN)" value={f.title_en} onChange={(v: string) => set("title_en", v)} />
            <Field label="Sponsor" value={f.sponsor} onChange={(v: string) => set("sponsor", v)} />
            <div className="flex items-center gap-2">
              <Checkbox id="thesis" checked={f.is_thesis} onCheckedChange={(c) => set("is_thesis", !!c)} />
              <Label htmlFor="thesis">เป็นวิทยานิพนธ์</Label>
            </div>
            <div>
              <Label>ความถี่รายงาน (เดือน)</Label>
              <Select value={f.report_frequency_months} onValueChange={(v) => set("report_frequency_months", v)}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="6">6 เดือน</SelectItem>
                  <SelectItem value="12">12 เดือน</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </>)}

          {step === 1 && (<>
            <Field label="ชื่อ-สกุล PI *" value={f.pi_name} onChange={(v: string) => set("pi_name", v)} />
            <Field label="วุฒิการศึกษา" value={f.pi_degree} onChange={(v: string) => set("pi_degree", v)} />
            <Field label="สถาบัน" value={f.pi_institution} onChange={(v: string) => set("pi_institution", v)} />
            <Field label="นามสกุลอังกฤษ (PI) *" value={f.pi_last_name_en} onChange={(v: string) => set("pi_last_name_en", v)} placeholder="เช่น KAE (a-z เท่านั้น)" />
            <Field label="อีเมล" value={f.pi_email} onChange={(v: string) => set("pi_email", v)} />
            <Field label="โทรศัพท์" value={f.pi_phone} onChange={(v: string) => set("pi_phone", v)} />
          </>)}

          {step === 2 && (<>
            <Field label="การออกแบบวิจัย" value={f.research_design} onChange={(v: string) => set("research_design", v)} />
            <div>
              <Label>วิธีการ</Label>
              <Textarea value={f.methods} onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => set("methods", e.target.value)} />
            </div>
            <Field label="ระยะเวลา (เดือน)" value={f.duration_months} onChange={(v: string) => set("duration_months", v)} />
            <Field label="สถานที่วิจัย" value={f.research_site} onChange={(v: string) => set("research_site", v)} />
            <div className="flex items-center gap-2">
              <Checkbox id="ct" checked={f.clinical_trial} onCheckedChange={(c) => set("clinical_trial", !!c)} />
              <Label htmlFor="ct">เป็น Clinical Trial</Label>
            </div>
          </>)}

          {step === 3 && (<>
            <Field label="ประเภทอาสาสมัคร" value={f.subject_types} onChange={(v: string) => set("subject_types", v)} />
            <Field label="การสรรหา" value={f.recruitment} onChange={(v: string) => set("recruitment", v)} />
            <Field label="การขอความยินยอม" value={f.consent} onChange={(v: string) => set("consent", v)} />
            <Field label="จำนวนอาสาสมัคร" value={f.subject_count} onChange={(v: string) => set("subject_count", v)} />
            <Field label="ค่าตอบแทน/สิ่งจูงใจ" value={f.incentives} onChange={(v: string) => set("incentives", v)} />
          </>)}

          {step === 4 && (<>
            <Label>มีการแต่งตั้ง DSMB หรือไม่?</Label>
            <Select value={f.dsmb} onValueChange={(v) => set("dsmb", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="YES">มี</SelectItem>
                <SelectItem value="NO">ไม่มี</SelectItem>
              </SelectContent>
            </Select>
          </>)}

          {step === 5 && (<>
            <p className="text-sm text-muted-foreground">ตรวจสอบเอกสารบังคับ (6.1-6.4)</p>
            {([
              ["full_protocol", "6.1 โครงร่างวิจัยฉบับเต็ม"],
              ["consent_form", "6.2 แบบฟอร์มยินยอม"],
              ["questionnaire", "6.3 แบบสอบถาม"],
              ["pi_cv", "6.4 ประวัติ PI"],
            ] as const).map(([k, label]) => (
              <div key={k} className="flex items-center gap-2">
                <Checkbox id={k} checked={f.docs[k]} onCheckedChange={(c) => set("docs", { ...f.docs, [k]: !!c })} />
                <Label htmlFor={k}>{label}</Label>
                <Badge className="ml-auto bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300">บังคับ</Badge>
              </div>
            ))}
          </>)}
        </CardContent>
      </Card>

      <div className="flex items-center justify-between">
        <Button variant="outline" onClick={() => setStep((prev) => Math.max(prev - 1, 0))} disabled={step === 0}>
          <ChevronLeft className="mr-1 h-4 w-4" />ก่อนหน้า
        </Button>
        <Button variant="ghost" onClick={() => { localStorage.setItem(DRAFT_KEY, JSON.stringify(f)); toast.success("บันทึกร่างแล้ว") }}>
          <Save className="mr-1 h-4 w-4" />บันทึกร่าง
        </Button>
        {step < 5 ? (
          <Button onClick={next}>ถัดไป<ChevronRight className="ml-1 h-4 w-4" /></Button>
        ) : (
          <Button onClick={submit}>ยื่นโครงการ</Button>
        )}
      </div>
    </div>
  )
}

function Field({ label, value, onChange, placeholder }: any) {
  return (
    <div>
      <Label>{label}</Label>
      <Input value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} />
    </div>
  )
}
