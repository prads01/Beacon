"use client"

import { Card } from "@/components/ui/card"
import { TrendingUp, Lightbulb } from "lucide-react"

export function AIInsights() {
  const strengths = [
    "Modular React architecture with clean component patterns",
    "Consistent code readability and documentation practices",
    "Strong grasp of async programming and concurrency",
    "Excellent problem-solving approach in refactoring",
    "Proficient in full-stack development workflows",
  ]

  const areasForGrowth = [
    "Algorithm optimization and data structure mastery",
    "Backend schema design and database normalization",
    "Microservices architecture patterns",
    "Advanced DevOps and CI/CD pipeline configuration",
    "Performance profiling and benchmarking techniques",
  ]

  return (
    <Card className="border border-border/50 bg-card/50 p-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <h2 className="text-2xl font-semibold text-foreground mb-6">Beacon's Insight</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Top Strengths */}
        <div>
          <div className="flex items-center gap-2 mb-4">
            <TrendingUp className="w-5 h-5 text-accent" />
            <h3 className="font-semibold text-foreground">Top Strengths</h3>
          </div>
          <ul className="space-y-3">
            {strengths.map((strength, i) => (
              <li key={i} className="flex gap-3 text-sm text-foreground">
                <span className="flex-shrink-0 w-1.5 h-1.5 rounded-full bg-accent mt-1.5" />
                {strength}
              </li>
            ))}
          </ul>
        </div>

        {/* Areas for Growth */}
        <div>
          <div className="flex items-center gap-2 mb-4">
            <Lightbulb className="w-5 h-5 text-accent" />
            <h3 className="font-semibold text-foreground">Areas for Growth</h3>
          </div>
          <ul className="space-y-3">
            {areasForGrowth.map((area, i) => (
              <li key={i} className="flex gap-3 text-sm text-foreground">
                <span className="flex-shrink-0 w-1.5 h-1.5 rounded-full bg-accent/60 mt-1.5" />
                {area}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </Card>
  )
}
