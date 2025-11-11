"use client"

import { Card } from "@/components/ui/card"
import { LineChart, Line, ResponsiveContainer, XAxis, YAxis } from "recharts"

export function ProjectSummaryCard() {
  const sparklineData = [{ value: 350 }, { value: 280 }, { value: 320 }, { value: 220 }, { value: 180 }, { value: 150 }]

  return (
    <Card className="border border-border/50 bg-card p-8 mb-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Left Column */}
        <div className="flex flex-col justify-center">
          <div className="mb-6">
            <div className="text-6xl font-bold text-foreground mb-2">
              86<span className="text-3xl text-muted-foreground">/100</span>
            </div>
            <p className="text-lg text-accent font-semibold">+21% improvement overall</p>
          </div>
        </div>

        {/* Right Column */}
        <div className="space-y-4">
          <div>
            <p className="text-foreground font-semibold mb-2">Project Summary</p>
            <p className="text-muted-foreground text-sm leading-relaxed">
              Beacon reduced average runtime by 48% across 12 files. Performance optimizations included removing N+1
              queries, implementing caching strategies, and parallelizing async operations.
            </p>
          </div>

          {/* Sparkline */}
          <div className="h-16 bg-background/40 rounded-lg p-2 border border-border/30">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={sparklineData}>
                <XAxis dataKey="name" hide />
                <YAxis hide />
                <Line
                  type="monotone"
                  dataKey="value"
                  stroke="var(--color-accent)"
                  strokeWidth={2}
                  dot={false}
                  isAnimationActive={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          <p className="text-xs text-muted-foreground">Last updated 2 hours ago</p>
        </div>
      </div>
    </Card>
  )
}
