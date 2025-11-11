"use client"

import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Calendar } from "lucide-react"

interface TimelinePoint {
  month: string
  score: number
  projects: number
}

interface SkillTimelineProps {
  skillsData?: any
}

export function SkillTimeline({ skillsData }: SkillTimelineProps) {
  const [hoveredPoint, setHoveredPoint] = useState<number | null>(null)

  const timelineData: TimelinePoint[] = skillsData?.timeline || [
    { month: "Jan", score: 72, projects: 2 },
    { month: "Feb", score: 74, projects: 2 },
    { month: "Mar", score: 76, projects: 3 },
    { month: "Apr", score: 78, projects: 3 },
    { month: "May", score: 81, projects: 4 },
    { month: "Jun", score: 83, projects: 4 },
    { month: "Jul", score: 84, projects: 5 },
    { month: "Aug", score: 85, projects: 5 },
    { month: "Sep", score: 87, projects: 5 },
  ]

  const minScore = Math.min(...timelineData.map((d) => d.score))
  const maxScore = Math.max(...timelineData.map((d) => d.score))
  const range = maxScore - minScore

  const chartHeight = 120
  const chartWidth = 800

  const points = timelineData.map((data, i) => {
    const x = (i / (timelineData.length - 1)) * chartWidth
    const normalizedScore = (data.score - minScore) / range
    const y = chartHeight - normalizedScore * chartHeight
    return { x, y, ...data }
  })

  const pathData = points.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ")

  return (
    <Card className="border border-border/50 bg-card/50 p-6">
      <div className="flex items-center gap-2 mb-6">
        <Calendar className="w-6 h-6 text-accent" />
        <h2 className="text-2xl font-semibold text-foreground">Skill Progress Over Time</h2>
      </div>

      <div className="w-full overflow-x-auto">
        <svg width={chartWidth + 40} height={chartHeight + 60} className="min-w-full">
          {/* Grid lines */}
          {[0, 0.5, 1].map((scale) => {
            const y = chartHeight - scale * chartHeight + 20
            return (
              <g key={scale}>
                <line
                  x1="20"
                  y1={y}
                  x2={chartWidth + 20}
                  y2={y}
                  stroke="currentColor"
                  strokeWidth="0.5"
                  className="text-border/30"
                  strokeDasharray="4,4"
                />
              </g>
            )
          })}

          {/* Line path */}
          <path
            d={pathData}
            fill="none"
            stroke="rgb(222, 110, 52)"
            strokeWidth="3"
            vectorEffect="non-scaling-stroke"
            transform="translate(20, 20)"
            strokeLinecap="round"
            strokeLinejoin="round"
            className="animate-in stroke-dasharray-[1000] stroke-dashoffset-[1000] duration-1000"
          />

          {/* Data points */}
          {points.map((point, i) => (
            <g key={i}>
              <circle
                cx={point.x + 20}
                cy={point.y + 20}
                r="4"
                fill="rgb(222, 110, 52)"
                className="cursor-pointer transition-all"
                onMouseEnter={() => setHoveredPoint(i)}
                onMouseLeave={() => setHoveredPoint(null)}
              />
              {hoveredPoint === i && (
                <g>
                  <circle
                    cx={point.x + 20}
                    cy={point.y + 20}
                    r="8"
                    fill="none"
                    stroke="rgb(222, 110, 52)"
                    strokeWidth="1"
                    opacity="0.3"
                  />
                  <text
                    x={point.x + 20}
                    y={point.y + 5}
                    textAnchor="middle"
                    className="text-xs font-semibold fill-foreground"
                  >
                    {point.score}/100
                  </text>
                </g>
              )}
            </g>
          ))}

          {/* X-axis labels */}
          {points.map((point, i) => (
            <text
              key={i}
              x={point.x + 20}
              y={chartHeight + 40}
              textAnchor="middle"
              className="text-xs fill-muted-foreground"
            >
              {point.month}
            </text>
          ))}

          {/* Y-axis label */}
          <text x="5" y="15" className="text-xs fill-muted-foreground font-medium">
            100
          </text>
          <text x="5" y={chartHeight + 25} className="text-xs fill-muted-foreground font-medium">
            {minScore}
          </text>
        </svg>
      </div>

      <div className="mt-4 text-xs text-muted-foreground text-center">
        You've improved by {maxScore - minScore} points over {timelineData.length} months with consistent growth in your
        projects
      </div>
    </Card>
  )
}
