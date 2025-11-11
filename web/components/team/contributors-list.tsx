"use client"

import { Card } from "@/components/ui/card"
import { ScrollAnimatedCard } from "@/components/scroll-animated-card"
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar"
import { Badge } from "@/components/ui/badge"

interface ContributorsListProps {
  teamData: any
}

export function ContributorsList({ teamData }: ContributorsListProps) {
  if (!teamData) return null

  const contributors = teamData.contributors

  return (
    <ScrollAnimatedCard>
      <Card className="border border-border/50 bg-gradient-to-br from-card to-card/50">
        <div className="p-6">
          <h2 className="text-xl font-bold text-foreground mb-6">Contributors</h2>

          <div className="space-y-4">
            {contributors.map((contributor: any, index: number) => (
              <div
                key={index}
                className="flex items-center gap-3 p-3 rounded-lg bg-card/30 border border-border/20 hover:bg-card/50 transition-colors"
              >
                <Avatar className="w-10 h-10">
                  <AvatarImage src={contributor.avatar || "/placeholder.svg"} alt={contributor.name} />
                  <AvatarFallback className="bg-accent/20 text-accent">{contributor.name[0]}</AvatarFallback>
                </Avatar>

                <div className="flex-1 min-w-0">
                  <p className="font-medium text-foreground text-sm">{contributor.name}</p>
                  <p className="text-xs text-muted-foreground">{contributor.role}</p>
                </div>

                <div className="text-right">
                  <p className="font-semibold text-sm text-foreground">{contributor.commits}</p>
                  <p className="text-xs text-muted-foreground">commits</p>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-6 p-4 bg-card/30 rounded-lg border border-border/20">
            <p className="text-xs text-muted-foreground mb-2">Top Contributor</p>
            <div className="flex items-center gap-2">
              <Avatar className="w-8 h-8">
                <AvatarImage src={contributors[0]?.avatar || "/placeholder.svg"} alt={contributors[0]?.name} />
                <AvatarFallback className="bg-accent/20 text-accent">{contributors[0]?.name[0]}</AvatarFallback>
              </Avatar>
              <span className="text-sm font-medium text-foreground">{contributors[0]?.name}</span>
              <Badge className="ml-auto bg-accent/20 text-accent text-xs">{contributors[0]?.commits} commits</Badge>
            </div>
          </div>
        </div>
      </Card>
    </ScrollAnimatedCard>
  )
}
