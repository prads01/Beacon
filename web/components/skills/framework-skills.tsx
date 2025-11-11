"use client"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Zap } from "lucide-react"

interface Framework {
  name: string
  proficiency: number
  projects: number
  lastUsed: string
  category: "Frontend" | "Backend" | "Database" | "DevOps"
  score: number
}

export function FrameworkSkills() {
  const frameworks: Framework[] = [
    {
      name: "Next.js",
      proficiency: 94,
      projects: 8,
      lastUsed: "2 days ago",
      category: "Frontend",
      score: 87,
    },
    {
      name: "Express.js",
      proficiency: 88,
      projects: 6,
      lastUsed: "1 week ago",
      category: "Backend",
      score: 79,
    },
    {
      name: "PostgreSQL",
      proficiency: 85,
      projects: 9,
      lastUsed: "3 days ago",
      category: "Database",
      score: 76,
    },
    {
      name: "Redux",
      proficiency: 82,
      projects: 5,
      lastUsed: "2 weeks ago",
      category: "Frontend",
      score: 73,
    },
    {
      name: "Docker",
      proficiency: 78,
      projects: 4,
      lastUsed: "1 week ago",
      category: "DevOps",
      score: 68,
    },
    {
      name: "Tailwind CSS",
      proficiency: 92,
      projects: 7,
      lastUsed: "Today",
      category: "Frontend",
      score: 85,
    },
  ]

  const getCategoryColor = (category: string) => {
    switch (category) {
      case "Frontend":
        return "bg-blue-500/10 text-blue-600 dark:text-blue-400 border-blue-500/30"
      case "Backend":
        return "bg-purple-500/10 text-purple-600 dark:text-purple-400 border-purple-500/30"
      case "Database":
        return "bg-green-500/10 text-green-600 dark:text-green-400 border-green-500/30"
      case "DevOps":
        return "bg-orange-500/10 text-orange-600 dark:text-orange-400 border-orange-500/30"
      default:
        return ""
    }
  }

  const getProficiencyColor = (proficiency: number) => {
    if (proficiency >= 90) return "text-accent"
    if (proficiency >= 80) return "text-yellow-600 dark:text-yellow-400"
    if (proficiency >= 70) return "text-blue-600 dark:text-blue-400"
    return "text-muted-foreground"
  }

  return (
    <Card className="border border-border/50 bg-card/50">
      <div className="p-6">
        <div className="flex items-center gap-2 mb-6">
          <Zap className="w-6 h-6 text-accent" />
          <h2 className="text-2xl font-semibold text-foreground">Frameworks & Technologies</h2>
        </div>

        <div className="grid grid-cols-1 gap-4">
          {frameworks.map((fw, idx) => (
            <div
              key={idx}
              className="p-4 rounded-lg bg-background/40 hover:bg-background/60 transition-colors border border-border/20 group"
            >
              <div className="flex items-start justify-between mb-3">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <h3 className="font-semibold text-foreground">{fw.name}</h3>
                    <Badge variant="outline" className={`text-xs border ${getCategoryColor(fw.category)}`}>
                      {fw.category}
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground">Used in {fw.projects} projects</p>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3 text-xs">
                <div>
                  <p className="text-muted-foreground mb-1">Proficiency</p>
                  <p className={`text-sm font-bold ${getProficiencyColor(fw.proficiency)}`}>{fw.proficiency}%</p>
                </div>
                <div>
                  <p className="text-muted-foreground mb-1">Skill Score</p>
                  <p className={`text-sm font-bold ${getProficiencyColor(fw.score)}`}>{fw.score}/100</p>
                </div>
                <div>
                  <p className="text-muted-foreground mb-1">Last Used</p>
                  <p className="text-sm font-semibold text-foreground">{fw.lastUsed}</p>
                </div>
              </div>

              {/* Proficiency Bar */}
              <div className="mt-3 bg-background/60 rounded-full h-1.5 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-accent to-accent/70 h-full transition-all duration-300"
                  style={{ width: `${fw.proficiency}%` }}
                />
              </div>
            </div>
          ))}
        </div>

        {/* Growth Insights */}
        <div className="mt-6 pt-6 border-t border-border/30">
          <p className="text-sm font-semibold text-foreground mb-3">Growth Insights</p>
          <div className="space-y-2 text-xs text-muted-foreground">
            <p>• Strongest in Frontend technologies (avg. 89% proficiency)</p>
            <p>• Recently improving DevOps skills with Docker (+15% this month)</p>
            <p>• Most experienced in React/Next.js ecosystem</p>
          </div>
        </div>
      </div>
    </Card>
  )
}
