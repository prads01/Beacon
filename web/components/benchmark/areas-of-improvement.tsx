"use client"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { TrendingUp } from "lucide-react"

interface ImprovementArea {
  id: string
  filename: string
  description: string
  module: string
  estimatedGain: number
}

interface AreasOfImprovementProps {
  filterBy: string
}

const improvementAreas: ImprovementArea[] = [
  {
    id: "1",
    filename: "user-service.ts",
    description: "Removed N+1 query pattern. Originally fetched all IDs then queried each individually.",
    module: "Database",
    estimatedGain: 12,
  },
  {
    id: "2",
    filename: "cache-handler.ts",
    description: "Replaced linear search through array with Map.get() for O(1) lookup time.",
    module: "Caching",
    estimatedGain: 8,
  },
  {
    id: "3",
    filename: "api-routes.ts",
    description: "Parallelized sequential database queries using Promise.all() for concurrent execution.",
    module: "API Routes",
    estimatedGain: 6,
  },
  {
    id: "4",
    filename: "payment-processor.ts",
    description: "Eliminated unnecessary SELECT query by using database-level computation in UPDATE.",
    module: "Database",
    estimatedGain: 10,
  },
  {
    id: "5",
    filename: "data-processor.ts",
    description: "Replaced concat loop with map function to avoid array copying overhead per iteration.",
    module: "Logic",
    estimatedGain: 5,
  },
  {
    id: "6",
    filename: "search-index.ts",
    description: "Optimized search with memoized toLowerCase calls to reduce redundant string operations.",
    module: "Frontend",
    estimatedGain: 7,
  },
]

export function AreasOfImprovement({ filterBy }: AreasOfImprovementProps) {
  const filtered =
    filterBy === "all"
      ? improvementAreas
      : improvementAreas.filter((area) => area.module.toLowerCase() === filterBy.toLowerCase())

  return (
    <div className="mb-8">
      <h2 className="text-2xl font-semibold text-foreground mb-4">Areas of Improvement</h2>
      <div className="grid gap-3">
        {filtered.length === 0 ? (
          <Card className="border border-border/50 bg-card p-6">
            <p className="text-muted-foreground text-center">No improvements found for the selected filter.</p>
          </Card>
        ) : (
          filtered.map((area) => (
            <Card key={area.id} className="border border-border/50 bg-card p-4 hover:bg-card/80 transition-colors">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="font-semibold text-foreground">{area.filename}</span>
                    <Badge variant="secondary" className="text-xs">
                      {area.module}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground leading-relaxed">{area.description}</p>
                </div>
                <div className="flex flex-col items-end gap-1 flex-shrink-0">
                  <div className="flex items-center gap-1">
                    <TrendingUp className="w-4 h-4 text-accent" />
                    <span className="text-sm font-semibold text-accent">+{area.estimatedGain}%</span>
                  </div>
                  <span className="text-xs text-muted-foreground">Estimated gain</span>
                </div>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  )
}
