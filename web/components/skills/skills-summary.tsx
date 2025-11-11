"use client"

import type React from "react"

import { Card } from "@/components/ui/card"
import { Trophy, Zap, TrendingUp } from "lucide-react"

interface SkillStat {
  label: string
  value: string | number
  icon: React.ReactNode
  color: string
}

export function SkillsSummary() {
  const stats: SkillStat[] = [
    {
      label: "Languages Mastered",
      value: "5",
      icon: <Trophy className="w-5 h-5" />,
      color: "text-accent",
    },
    {
      label: "Frameworks & Tech",
      value: "12",
      icon: <Zap className="w-5 h-5" />,
      color: "text-accent",
    },
    {
      label: "Skill Growth",
      value: "28%",
      icon: <TrendingUp className="w-5 h-5" />,
      color: "text-accent",
    },
  ]

  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
      {stats.map((stat, idx) => (
        <Card key={idx} className="border border-border/50 bg-gradient-to-br from-card to-card/50 p-6">
          <div className="flex items-center justify-between mb-4">
            <span className="text-sm text-muted-foreground font-medium">{stat.label}</span>
            <div className={`${stat.color}`}>{stat.icon}</div>
          </div>
          <p className="text-3xl font-bold text-foreground">{stat.value}</p>
        </Card>
      ))}
    </div>
  )
}
