"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Zap, BarChart3, Lightbulb, GitBranch, Settings, LogOut, ChevronDown, Users } from "lucide-react"
import { ThemeSwitcher } from "@/components/theme-switcher"
import { useProject } from "@/lib/project-context"

interface AppNavProps {
  user?: {
    name: string
    image?: string
    email: string
  }
}

export function AppNav({ user }: AppNavProps) {
  const pathname = usePathname()
  const { currentProject } = useProject()

  const isActive = (path: string) => pathname === path

  const navItems = [
    { label: "Dashboard", href: "/dashboard", icon: BarChart3 },
    ...(currentProject?.isTeamCollaborated ? [{ label: "Team", href: "/team", icon: Users }] : []),
    { label: "Benchmark", href: "/benchmark", icon: Lightbulb },
    { label: "Architecture", href: "/architecture", icon: GitBranch },
    { label: "Skills", href: "/skills", icon: Zap },
  ]

  return (
    <header className="sticky top-0 z-50 w-full border-b border-border bg-card shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/dashboard" className="flex items-center gap-2 hover:opacity-80 transition-opacity">
            <div className="relative">
              <Zap className="w-6 h-6 text-accent" strokeWidth={2} />
              <div className="absolute inset-0 bg-accent/20 rounded-full blur-md" />
            </div>
            <span className="font-bold text-lg text-foreground">Beacon</span>
          </Link>

          {/* Navigation Items */}
          <nav className="hidden md:flex items-center gap-1">
            {navItems.map((item, index) => {
              const Icon = item.icon
              const active = isActive(item.href)
              const isSkillsTab = item.label === "Skills"
              return (
                <div key={item.href} className={isSkillsTab ? "ml-6" : ""}>
                  <Link
                    href={item.href}
                    className={`px-3 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2 ${
                      active ? "bg-accent/15 text-accent" : "text-muted-foreground hover:text-foreground hover:bg-muted"
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    {item.label}
                  </Link>
                </div>
              )
            })}
          </nav>

          {/* Right Side Actions */}
          <div className="flex items-center gap-3">
            {/* Project Switcher */}
            <Link href="/projects">
              <Button
                variant="outline"
                className="hidden sm:flex items-center gap-2 border-border text-foreground hover:bg-muted bg-secondary"
              >
                <span className="text-sm">{currentProject?.name || "Select Project"}</span>
                <ChevronDown className="w-4 h-4" />
              </Button>
            </Link>

            {/* Theme Switcher */}
            <ThemeSwitcher />

            {/* User Menu */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="relative w-10 h-10 rounded-full p-0">
                  <Avatar className="w-10 h-10">
                    <AvatarImage src={user?.image || "/placeholder.svg"} alt={user?.name} />
                    <AvatarFallback className="bg-accent/20 text-accent">
                      {user?.name?.[0]?.toUpperCase()}
                    </AvatarFallback>
                  </Avatar>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                <DropdownMenuLabel>
                  <div className="flex flex-col gap-1">
                    <p className="font-semibold">{user?.name}</p>
                    <p className="text-xs text-muted-foreground">{user?.email}</p>
                  </div>
                </DropdownMenuLabel>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="flex items-center gap-2">
                  <Settings className="w-4 h-4" />
                  Settings
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem className="text-destructive flex items-center gap-2">
                  <LogOut className="w-4 h-4" />
                  Sign out
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </div>
      </div>
    </header>
  )
}
