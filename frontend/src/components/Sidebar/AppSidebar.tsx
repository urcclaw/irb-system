import { Home, Users, FolderOpen, PlusCircle, Award } from "lucide-react"

import { SidebarAppearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
} from "@/components/ui/sidebar"
import useAuth from "@/hooks/useAuth"
import { type Item, Main } from "./Main"
import { User } from "./User"

const baseItems: Item[] = [
  { icon: Home, title: "Dashboard", path: "/" },
]

const researcherItems: Item[] = [
  { icon: FolderOpen, title: "Projects", path: "/researcher/protocols" },
  { icon: PlusCircle, title: "Submit Protocol", path: "/researcher/submit" },
  { icon: Award, title: "GCP Certificates", path: "/researcher/gcp-certificates" },
]

export function AppSidebar() {
  const { user: currentUser } = useAuth()

  let items = baseItems

  if (currentUser?.is_superuser) {
    items = [...items, { icon: Users, title: "Admin", path: "/admin" }]
  }

  // TODO: เช็ค role field ใน UserPublic ก่อน
  // if (currentUser?.role === "RESEARCHER" || currentUser?.role === "ADMIN") {
  //   items = [...items, ...researcherItems]
  // }

  // ชั่วคราว: แสดง researcher links สำหรับทุกคน
  items = [...items, ...researcherItems]

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="px-4 py-6 group-data-[collapsible=icon]:px-0 group-data-[collapsible=icon]:items-center">
        <Logo variant="responsive" />
      </SidebarHeader>
      <SidebarContent>
        <Main items={items} />
      </SidebarContent>
      <SidebarFooter>
        <SidebarAppearance />
        <User user={currentUser} />
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar
