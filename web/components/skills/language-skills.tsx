"use client"

import { Card } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { Code2 } from "lucide-react"

interface LanguageSkill {
  name: string
  proficiency: number
  files: number
  linesOfCode: number
  trend: number
  experience: "Expert" | "Intermediate" | "Beginner"
}

export function LanguageSkills() {
  const languages: LanguageSkill[] = [
    {
      name: "TypeScript",
      proficiency: 95,
      files: 342,
      linesOfCode: 45230,
      trend: 12,
      experience: "Expert",
    },
    {
      name: "React",
      proficiency: 92,
      files: 128,
      linesOfCode: 18950,
      trend: 8,
      experience: "Expert",
    },
    {
      name: "Node.js",
      proficiency: 88,
      files: 94,
      linesOfCode: 14220,
      trend: 5,
      experience: "Expert",
    },
    {
      name: "Python",
      proficiency: 76,
      files: 45,
      linesOfCode: 8930,
      trend: 15,
      experience: "Intermediate",
    },
    {
      name: "SQL",
      proficiency: 82,
      files: 67,
      linesOfCode: 12450,
      trend: 3,
      experience: "Intermediate",
    },
  ]

  const getExperienceBadgeColor = (experience: string) => {
    switch (experience) {
      case "Expert":
        return "bg-accent/20 text-accent border-accent/30"
      case "Intermediate":
        return "bg-yellow-500/10 text-yellow-600 dark:text-yellow-400 border-yellow-500/30"
      default:
        return "bg-blue-500/10 text-blue-600 dark:text-blue-400 border-blue-500/30"
    }
  }

  return (
    <Card className="border border-border/50 bg-card/50">
      <div className="p-6">
        <div className="flex items-center gap-2 mb-6">
          <Code2 className="w-6 h-6 text-accent" />
          <h2 className="text-2xl font-semibold text-foreground">Programming Languages</h2>
        </div>

        <div className="space-y-6">
          {languages.map((lang, idx) => (
            <div key={idx} className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="font-semibold text-foreground">{lang.name}</span>
                  <Badge variant="outline" className={`text-xs border ${getExperienceBadgeColor(lang.experience)}`}>
                    {lang.experience}
                  </Badge>
                </div>
                <div className="text-right">
                  <span className="font-bold text-accent">{lang.proficiency}%</span>
                  <span className="text-xs text-accent ml-1">+{lang.trend}%</span>
                </div>
              </div>

              <Progress value={lang.proficiency} className="h-2" />

              <div className="grid grid-cols-2 gap-2 text-xs text-muted-foreground">
                <div>
                  <p className="font-medium text-foreground">{lang.files}</p>
                  <p>Files</p>
                </div>
                <div>
                  <p className="font-medium text-foreground">{lang.linesOfCode.toLocaleString()}</p>
                  <p>Lines of Code</p>
                </div>
              </div>

              {idx < languages.length - 1 && <div className="border-t border-border/30 mt-4" />}
            </div>
          ))}
        </div>
      </div>
    </Card>
  )
}
