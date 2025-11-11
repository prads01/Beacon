"use client"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Zap } from "lucide-react"

const improvementAreas = [
  {
    id: "1",
    fileName: "dataHandler.ts",
    description: "Reduced redundant sorting operations, improving runtime efficiency.",
    category: "Algorithm Optimization",
  },
  {
    id: "2",
    fileName: "memoryManager.js",
    description: "Implement garbage collection strategies to reduce peak memory usage.",
    category: "Memory Management",
  },
  {
    id: "3",
    fileName: "queryOptimizer.ts",
    description: "Optimize JOIN operations and add strategic indexing for faster retrieval.",
    category: "Database Efficiency",
  },
  {
    id: "4",
    fileName: "renderEngine.tsx",
    description: "Use memoization and lazy loading to reduce unnecessary re-renders.",
    category: "UI Performance",
  },
]

export function AreasOfImprovementPredicted() {
  return (
    <div className="mb-12">
      <h2 className="text-2xl font-bold text-foreground mb-8">Areas of Improvement</h2>

      <div className="flex justify-center mb-10">
        <Card className="border border-border/50 bg-card p-8 w-full max-w-sm text-center">
          <div className="flex items-center justify-center w-16 h-16 rounded-full bg-accent/10 mb-6 mx-auto">
            <Zap className="w-8 h-8 text-accent" />
          </div>
          <div className="mb-6">
            <p className="text-sm text-muted-foreground mb-2">Predicted Score</p>
            <p className="text-5xl font-bold text-foreground">92</p>
            <p className="text-lg text-muted-foreground">/100</p>
          </div>
          <div className="w-full bg-border/30 rounded-full h-2 mb-6">
            <div className="bg-accent h-2 rounded-full" style={{ width: "92%" }}></div>
          </div>
          <p className="text-sm text-muted-foreground">
            Estimated <span className="font-semibold text-accent">+6% overall efficiency increase</span>
          </p>
        </Card>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {improvementAreas.map((area) => (
          <Card
            key={area.id}
            className="border border-border/50 bg-card p-5 hover:shadow-md hover:border-accent/30 transition-all duration-200 cursor-pointer"
          >
            {/* File name */}
            <h3 className="font-semibold text-foreground text-base mb-3">{area.fileName}</h3>

            {/* Divider */}
            <div className="h-px bg-border/40 mb-3"></div>

            {/* Description */}
            <p className="text-sm text-muted-foreground leading-relaxed mb-4">{area.description}</p>

            {/* Category badge */}
            <Badge variant="secondary" className="text-xs bg-accent/10 text-accent border-accent/20">
              {area.category}
            </Badge>
          </Card>
        ))}
      </div>
    </div>
  )
}
