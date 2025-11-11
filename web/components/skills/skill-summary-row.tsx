"use client"

import { Card } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Sparkles } from "lucide-react"

interface SkillSummaryRowProps {
  skillsData?: any
}

export function SkillSummaryRow({ skillsData }: SkillSummaryRowProps) {
  const summary = skillsData?.summary || {
    overallScore: 87,
    experienceLevel: "Advanced",
    languages: 5,
    frameworks: 12,
    growthYoY: 28,
  }

  return (
    <Card className="w-full border border-border/50 bg-card p-6 mb-12">
      <div className="flex items-center justify-between gap-8">
        {/* Left: Overall Skill Score */}
        <div className="flex-shrink-0">
          <div className="flex items-center gap-2 mb-2">
            <Sparkles className="w-5 h-5 text-accent" />
            <span className="text-xs font-medium text-muted-foreground uppercase tracking-wide">Overall Score</span>
          </div>
          <div className="text-4xl font-bold text-foreground">
            {summary.overallScore}
            <span className="text-lg text-muted-foreground">/100</span>
          </div>
        </div>

        {/* Center: Experience Level with Progress Bar */}
        <div className="flex-1 min-w-[200px]">
          <div className="flex justify-between items-center mb-2">
            <span className="text-xs font-medium text-muted-foreground uppercase tracking-wide">Experience Level</span>
            <span className="text-xs font-semibold text-foreground">{summary.experienceLevel}</span>
          </div>
          <Progress value={summary.overallScore} className="h-2" />
          <div className="flex justify-between mt-2 text-xs text-muted-foreground">
            <span>Intermediate</span>
            <span>Advanced</span>
            <span>Expert</span>
          </div>
        </div>

        {/* Right: Summary Metrics */}
        <div className="flex-shrink-0 grid grid-cols-3 gap-6 text-center">
          <div>
            <p className="text-2xl font-bold text-accent mb-0.5">{summary.languages}</p>
            <p className="text-xs text-muted-foreground">Languages</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-accent mb-0.5">{summary.frameworks}</p>
            <p className="text-xs text-muted-foreground">Frameworks</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-accent mb-0.5">+{summary.growthYoY}%</p>
            <p className="text-xs text-muted-foreground">Growth YoY</p>
          </div>
        </div>
      </div>
    </Card>
  )
}
