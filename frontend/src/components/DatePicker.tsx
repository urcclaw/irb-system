import * as React from "react"
import { format, parseISO } from "date-fns"
import { Calendar as CalendarIcon, ChevronDown } from "lucide-react"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { Calendar } from "@/components/ui/calendar"

type Props = {
  value?: string | null
  onChange: (v: string | null) => void
  placeholder?: string
}

export function DatePicker({ value, onChange, placeholder = "เลือกวันที่" }: Props) {
  const [open, setOpen] = React.useState(false)
  const date = value ? parseISO(value) : undefined

  function handleSelect(d: Date | undefined) {
    onChange(d ? format(d, "yyyy-MM-dd") : null)
    setOpen(false) // ปิดด้วย React state → ไม่มี overlay → ไม่มี click-through
  }

  return (
    <div className="space-y-2">
      <Button
        type="button"
        variant="outline"
        onClick={() => setOpen((o) => !o)}
        className={cn("w-full justify-between font-normal", !date && "text-muted-foreground")}
      >
        <span className="flex items-center gap-2">
          <CalendarIcon className="h-4 w-4" />
          {date ? format(date, "dd/MM/yyyy") : placeholder}
        </span>
        <ChevronDown className="h-4 w-4 opacity-50" />
      </Button>

      {open && (
        <div className="rounded-md border bg-background p-2">
          <Calendar mode="single" selected={date} onSelect={handleSelect} className="mx-auto" />
        </div>
      )}
    </div>
  )
}
