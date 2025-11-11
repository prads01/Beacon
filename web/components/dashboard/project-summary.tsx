"use client"

import type React from "react"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { TrendingUp, AlertCircle, Code2 } from "lucide-react"

interface ProjectMetric {
  label: string
  value: string | number
  change: number
  icon: React.ReactNode
}

interface ProjectSummaryProps {
  projectData: any
}

export function ProjectSummary({ projectData }: ProjectSummaryProps) {
  const metrics: ProjectMetric[] = [
    {
      label: "Performance Improvements",
      value: projectData.projectMetrics.performanceImprovements,
      change: 8,
      icon: <TrendingUp className="w-5 h-5" />,
    },
    {
      label: "Functions Refactored",
      value: projectData.projectMetrics.functionsRefactored,
      change: 5,
      icon: <AlertCircle className="w-5 h-5" />,
    },
  ]

  return (
    <Card className="border border-border/50 bg-gradient-to-br from-card to-card/50">
      <div className="p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-semibold text-foreground">Project Overview</h2>
          <Badge className="bg-accent/20 text-accent border-none">{projectData.projectMetrics.name || "Project"}</Badge>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {metrics.map((metric, idx) => (
            <div key={idx} className="p-4 rounded-lg bg-background/40 hover:bg-background/60 transition-colors">
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm text-muted-foreground font-medium">{metric.label}</span>
                <div className="text-accent/60">{metric.icon}</div>
              </div>
              <div className="flex items-baseline gap-2">
                <span className="text-2xl font-bold text-foreground">{metric.value}</span>
                <span className="text-xs text-accent font-semibold">+{metric.change}%</span>
              </div>
            </div>
          ))}
        </div>

        <div className="mt-6 pt-6 border-t border-border/30">
          <div className="flex items-start gap-3">
            <div className="w-8 h-8 rounded-full bg-accent/10 flex items-center justify-center flex-shrink-0 mt-0.5">
              <Code2 className="w-4 h-4 text-accent" />
            </div>
            <div>
              <p className="text-sm font-medium text-foreground">Real-time Monitoring Active</p>
              <p className="text-xs text-muted-foreground">Beacon is analyzing your code changes as you type</p>
            </div>
          </div>
        </div>
      </div>
    </Card>
  )
}
