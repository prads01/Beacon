"use client"

import { Card } from "@/components/ui/card"
import { TrendingUp, Lightbulb } from "lucide-react"

interface BeaconAnalysisProps {
  skillsData?: any
}

export function BeaconAnalysis({ skillsData }: BeaconAnalysisProps) {
  const analysis = skillsData?.beaconAnalysis || {
    strengths: [
      "Modular React architecture with clean component patterns",
      "Consistent code readability and documentation practices",
      "Strong grasp of async programming and concurrency",
      "Excellent problem-solving approach in refactoring",
      "Proficient in full-stack development workflows",
    ],
    areasForGrowth: [
      "Algorithm optimization and data structure mastery",
      "Backend schema design and database normalization",
      "Microservices architecture patterns",
      "Advanced DevOps and CI/CD pipeline configuration",
      "Performance profiling and benchmarking techniques",
    ],
    lastUpdated: "3 days ago",
  }

  return (
    <Card className="border border-border/50 bg-card/50 p-8 animate-in fade-in slide-in-from-bottom-4 duration-500 mt-12">
      <h2 className="text-2xl font-semibold text-foreground mb-8">Beacon's Analysis</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Top Strengths */}
        <div>
          <div className="flex items-center gap-2 mb-5">
            <TrendingUp className="w-5 h-5 text-accent" />
            <h3 className="font-semibold text-foreground">Top Strengths</h3>
          </div>
          <ul className="space-y-3">
            {analysis.strengths.map((strength: string, i: number) => (
              <li key={i} className="flex gap-3 text-sm text-foreground">
                <span className="flex-shrink-0 w-1.5 h-1.5 rounded-full bg-accent mt-1.5" />
                <span className="line-clamp-2">{strength}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Divider */}
        <div className="hidden lg:block absolute left-1/2 top-0 bottom-0 w-px bg-border/30 transform -translate-x-1/2" />

        {/* Areas for Growth */}
        <div>
          <div className="flex items-center gap-2 mb-5">
            <Lightbulb className="w-5 h-5 text-accent" />
            <h3 className="font-semibold text-foreground">Areas for Growth</h3>
          </div>
          <ul className="space-y-3">
            {analysis.areasForGrowth.map((area: string, i: number) => (
              <li key={i} className="flex gap-3 text-sm text-foreground">
                <span className="flex-shrink-0 w-1.5 h-1.5 rounded-full bg-accent/60 mt-1.5" />
                <span className="line-clamp-2">{area}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Footer */}
      <div className="mt-8 pt-6 border-t border-border/30 text-center">
        <p className="text-xs text-muted-foreground">
          Updated {analysis.lastUpdated} — Beacon continuously monitors your skill evolution.
        </p>
      </div>
    </Card>
  )
}
