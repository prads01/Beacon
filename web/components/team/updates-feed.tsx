"use client"

import { Card } from "@/components/ui/card"
import { ScrollAnimatedCard } from "@/components/scroll-animated-card"
import { Badge } from "@/components/ui/badge"
import { GitMerge, Bug, Zap } from "lucide-react"

interface UpdatesFeedProps {
  teamData: any
}

export function UpdatesFeed({ teamData }: UpdatesFeedProps) {
  if (!teamData) return null

  const updates = teamData.updates

  const getUpdateIcon = (type: string) => {
    switch (type) {
      case "feature":
        return <Zap className="w-4 h-4 text-green-500" />
      case "bugfix":
        return <Bug className="w-4 h-4 text-red-500" />
      case "merge":
        return <GitMerge className="w-4 h-4 text-blue-500" />
      default:
        return <GitMerge className="w-4 h-4 text-accent" />
    }
  }

  const getBadgeVariant = (type: string) => {
    switch (type) {
      case "feature":
        return "bg-green-500/20 text-green-700"
      case "bugfix":
        return "bg-red-500/20 text-red-700"
      case "merge":
        return "bg-blue-500/20 text-blue-700"
      default:
        return "bg-accent/20 text-accent"
    }
  }

  return (
    <ScrollAnimatedCard>
      <Card className="border border-border/50 bg-gradient-to-br from-card to-card/50">
        <div className="p-6">
          <h2 className="text-xl font-bold text-foreground mb-6">Recent Updates</h2>

          <div className="space-y-4">
            {updates.map((update: any, index: number) => (
              <div
                key={index}
                className="flex gap-4 p-4 rounded-lg bg-card/30 border border-border/20 hover:bg-card/50 transition-colors"
              >
                <div className="flex-shrink-0 mt-1">{getUpdateIcon(update.type)}</div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <h3 className="font-semibold text-foreground text-sm">{update.title}</h3>
                    <Badge className={`flex-shrink-0 text-xs ${getBadgeVariant(update.type)}`}>{update.type}</Badge>
                  </div>
                  <p className="text-sm text-muted-foreground mb-2">{update.description}</p>
                  <div className="flex items-center justify-between">
                    <p className="text-xs text-muted-foreground">{update.author}</p>
                    <p className="text-xs text-muted-foreground">{update.timestamp}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </Card>
    </ScrollAnimatedCard>
  )
}
