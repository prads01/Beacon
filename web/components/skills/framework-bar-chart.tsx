"use client"

import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Zap, ChevronDown } from "lucide-react"

interface Framework {
  name: string
  proficiency: number
  category: "Frontend" | "Backend" | "Database" | "DevOps"
  details?: string[]
}

export function FrameworkBarChart() {
  const [expandedFramework, setExpandedFramework] = useState<string | null>(null)
  const [hoveredBar, setHoveredBar] = useState<string | null>(null)

  const frameworks: Framework[] = [
    {
      name: "Next.js",
      proficiency: 94,
      category: "Frontend",
      details: ["Server components", "App router", "Static generation"],
    },
    {
      name: "React",
      proficiency: 92,
      category: "Frontend",
      details: ["Hooks", "Context API", "Component composition"],
    },
    {
      name: "Tailwind CSS",
      proficiency: 92,
      category: "Frontend",
      details: ["Responsive design", "Custom utilities", "Component library"],
    },
    {
      name: "Express.js",
      proficiency: 88,
      category: "Backend",
      details: ["Middleware", "Routing", "API design"],
    },
    {
      name: "PostgreSQL",
      proficiency: 85,
      category: "Database",
      details: ["Query optimization", "Schema design", "Indexing"],
    },
    {
      name: "Docker",
      proficiency: 78,
      category: "DevOps",
      details: ["Containerization", "Multi-stage builds", "Docker Compose"],
    },
  ]

  const getCategoryColor = (category: string) => {
    switch (category) {
      case "Frontend":
        return "bg-blue-500/20 text-blue-700 dark:text-blue-300 border-blue-500/30"
      case "Backend":
        return "bg-purple-500/20 text-purple-700 dark:text-purple-300 border-purple-500/30"
      case "Database":
        return "bg-green-500/20 text-green-700 dark:text-green-300 border-green-500/30"
      case "DevOps":
        return "bg-orange-500/20 text-orange-700 dark:text-orange-300 border-orange-500/30"
      default:
        return ""
    }
  }

  return (
    <Card className="border border-border/50 bg-card/50 p-6">
      <div className="flex items-center gap-2 mb-6">
        <Zap className="w-6 h-6 text-accent" />
        <h2 className="text-2xl font-semibold text-foreground">Framework & Tool Proficiency</h2>
      </div>

      <div className="space-y-4">
        {frameworks.map((fw) => (
          <div key={fw.name}>
            <div
              onMouseEnter={() => setHoveredBar(fw.name)}
              onMouseLeave={() => setHoveredBar(null)}
              onClick={() => setExpandedFramework(expandedFramework === fw.name ? null : fw.name)}
              className="cursor-pointer"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <Badge variant="outline" className={`text-xs border ${getCategoryColor(fw.category)}`}>
                    {fw.category}
                  </Badge>
                  <span className="font-semibold text-foreground">{fw.name}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold text-accent">{fw.proficiency}%</span>
                  {fw.details && (
                    <ChevronDown
                      className={`w-4 h-4 text-muted-foreground transition-transform ${
                        expandedFramework === fw.name ? "rotate-180" : ""
                      }`}
                    />
                  )}
                </div>
              </div>

              <div className="w-full bg-background/40 rounded-full h-2.5 overflow-hidden border border-border/20">
                <div
                  className="bg-gradient-to-r from-accent to-accent/70 h-full transition-all duration-300 ease-out"
                  style={{
                    width: `${fw.proficiency}%`,
                    transform: hoveredBar === fw.name ? "scaleX(1.02)" : "scaleX(1)",
                    transformOrigin: "left",
                  }}
                />
              </div>
            </div>

            {expandedFramework === fw.name && fw.details && (
              <div className="mt-3 p-3 rounded-lg bg-background/40 border border-border/20 animate-in fade-in slide-in-from-top-2 duration-200">
                <p className="text-xs font-medium text-muted-foreground mb-2">Key Skills:</p>
                <div className="flex flex-wrap gap-2">
                  {fw.details.map((detail) => (
                    <Badge key={detail} variant="secondary" className="text-xs">
                      {detail}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </Card>
  )
}
