"use client"

import { Card } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Sparkles } from "lucide-react"

export function SkillOverviewSummary() {
  return (
    <Card className="w-full border border-border/50 bg-card p-8 mb-8">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <Sparkles className="w-6 h-6 text-accent" />
            <span className="text-sm font-medium text-muted-foreground">Overall Skill Score</span>
          </div>
          <h1 className="text-5xl font-bold text-foreground mb-3">
            87<span className="text-2xl text-muted-foreground">/100</span>
          </h1>
          <p className="text-sm text-muted-foreground mb-4">Analyzed 8,240 lines of code across 3 projects</p>

          {/* Experience Level Progress Bar */}
          <div className="w-full max-w-xs">
            <div className="flex justify-between items-center mb-2">
              <span className="text-xs font-medium text-muted-foreground">Experience Level</span>
              <span className="text-xs font-semibold text-foreground">Advanced</span>
            </div>
            <Progress value={87} className="h-2" />
          </div>
        </div>

        {/* Skill Distribution Summary */}
        <div className="grid grid-cols-3 gap-6 text-center">
          <div>
            <p className="text-2xl font-bold text-accent mb-1">5</p>
            <p className="text-xs text-muted-foreground">Languages</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-accent mb-1">12</p>
            <p className="text-xs text-muted-foreground">Frameworks</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-accent mb-1">+28%</p>
            <p className="text-xs text-muted-foreground">Growth YoY</p>
          </div>
        </div>
      </div>
    </Card>
  )
}
