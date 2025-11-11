"use client"

import { Card } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { CheckCircle2, Zap } from "lucide-react"
import { ScrollAnimatedCard } from "@/components/scroll-animated-card"

interface ProgressCardProps {
  projectData: any
}

export function ProgressCard({ projectData }: ProgressCardProps) {
  const projectGoal = projectData.projectProgress.goal
  const completionPercentage = projectData.projectProgress.completionPercentage
  const estimatedCompletion = projectData.projectProgress.estimatedCompletion
  const milestones = projectData.projectProgress.milestones

  return (
    <ScrollAnimatedCard>
      <Card className="border border-border/50 bg-gradient-to-br from-card/50 to-card">
        <div className="p-6">
          <div className="flex items-center gap-2 mb-6">
            <Zap className="w-5 h-5 text-accent" />
            <h2 className="text-xl font-semibold text-foreground">Project Progress</h2>
          </div>

          <div className="space-y-6">
            {/* Goal */}
            <div>
              <p className="text-sm text-muted-foreground mb-3">Goal: {projectGoal}</p>
              <div className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-foreground">Completion Rate</span>
                  <span className="text-lg font-bold text-accent">{completionPercentage}%</span>
                </div>
                <Progress value={completionPercentage} className="h-2" />
              </div>
            </div>

            {/* Milestones */}
            <div>
              <h3 className="text-sm font-semibold text-foreground mb-3">Milestones</h3>
              <div className="space-y-2">
                {milestones.map((milestone: any, idx: number) => (
                  <div
                    key={idx}
                    className="flex items-center gap-3 p-3 rounded-lg bg-background/40 hover:bg-background/60 transition-colors"
                  >
                    <div className={`flex-shrink-0 ${milestone.completed ? "text-accent" : "text-muted-foreground"}`}>
                      <CheckCircle2 className="w-5 h-5" />
                    </div>
                    <span
                      className={`text-sm ${milestone.completed ? "text-foreground line-through opacity-60" : "text-foreground"}`}
                    >
                      {milestone.name}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Estimated Time */}
            <div className="pt-3 border-t border-border/30">
              <p className="text-xs text-muted-foreground">
                Estimated completion: <span className="font-semibold text-foreground">{estimatedCompletion}</span>
              </p>
            </div>
          </div>
        </div>
      </Card>
    </ScrollAnimatedCard>
  )
}
