"use client"

import { Card } from "@/components/ui/card"
import { ScrollAnimatedCard } from "@/components/scroll-animated-card"
import { Users, GitCommit, Calendar } from "lucide-react"

interface TeamSummaryProps {
  teamData: any
}

export function TeamSummary({ teamData }: TeamSummaryProps) {
  if (!teamData) return null

  const activity = teamData.activity

  return (
    <ScrollAnimatedCard>
      <Card className="border border-border/50 bg-gradient-to-br from-card to-card/50">
        <div className="p-6">
          <h2 className="text-xl font-bold text-foreground mb-6">Recent Activity</h2>

          <div className="space-y-6">
            {/* Summary Stats */}
            <div className="grid grid-cols-3 gap-4">
              <div className="bg-card/50 rounded-lg p-4 border border-border/30">
                <div className="flex items-center gap-2 mb-2">
                  <Users className="w-5 h-5 text-accent" />
                  <span className="text-sm text-muted-foreground">Team Members</span>
                </div>
                <p className="text-2xl font-bold text-foreground">{activity.teamMembers}</p>
              </div>
              <div className="bg-card/50 rounded-lg p-4 border border-border/30">
                <div className="flex items-center gap-2 mb-2">
                  <GitCommit className="w-5 h-5 text-accent" />
                  <span className="text-sm text-muted-foreground">Commits This Week</span>
                </div>
                <p className="text-2xl font-bold text-foreground">{activity.commitsThisWeek}</p>
              </div>
              <div className="bg-card/50 rounded-lg p-4 border border-border/30">
                <div className="flex items-center gap-2 mb-2">
                  <Calendar className="w-5 h-5 text-accent" />
                  <span className="text-sm text-muted-foreground">Active Days</span>
                </div>
                <p className="text-2xl font-bold text-foreground">{activity.activeDays}</p>
              </div>
            </div>

            {/* Last Activity Summary */}
            <div className="bg-card/30 rounded-lg p-4 border border-border/20">
              <p className="text-sm text-muted-foreground mb-2">Last Activity</p>
              <p className="text-foreground">{activity.lastActivitySummary}</p>
              <p className="text-xs text-muted-foreground mt-2">{activity.lastActivityTime}</p>
            </div>
          </div>
        </div>
      </Card>
    </ScrollAnimatedCard>
  )
}
