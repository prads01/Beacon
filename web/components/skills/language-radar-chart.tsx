"use client"

import type React from "react"

import { useState } from "react"
import { Card } from "@/components/ui/card"
import { Code2 } from "lucide-react"

interface Language {
  name: string
  score: number
  lines: number
  strength?: string
  color: string
}

export function LanguageRadarChart() {
  const [hoveredLanguage, setHoveredLanguage] = useState<string | null>(null)
  const [tooltipPos, setTooltipPos] = useState({ x: 0, y: 0 })

  const languages: Language[] = [
    {
      name: "TypeScript",
      score: 95,
      lines: 45230,
      strength: "Consistent modular patterns and efficient type safety.",
      color: "bg-blue-500",
    },
    {
      name: "React",
      score: 92,
      lines: 18950,
      strength: "Expert in component architecture and hooks.",
      color: "bg-cyan-400",
    },
    {
      name: "Node.js",
      score: 88,
      lines: 14220,
      strength: "Proficient in async patterns and APIs.",
      color: "bg-green-600",
    },
    {
      name: "Python",
      score: 76,
      lines: 8930,
      strength: "Growing expertise in data processing.",
      color: "bg-yellow-600",
    },
    {
      name: "SQL",
      score: 82,
      lines: 12450,
      strength: "Strong in query optimization and schema design.",
      color: "bg-purple-600",
    },
  ]

  const size = 300
  const center = size / 2
  const radius = 80

  const angleSlice = (Math.PI * 2) / languages.length
  const points = languages.map((_, i) => {
    const angle = angleSlice * i - Math.PI / 2
    const x = center + radius * Math.cos(angle)
    const y = center + radius * Math.sin(angle)
    return { x, y }
  })

  const dataPoints = languages.map((lang, i) => {
    const angle = angleSlice * i - Math.PI / 2
    const distance = (lang.score / 100) * radius
    const x = center + distance * Math.cos(angle)
    const y = center + distance * Math.sin(angle)
    return { x, y, ...lang }
  })

  const pathData = dataPoints.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ") + " Z"

  const hoveredIndex = languages.findIndex((lang) => lang.name === hoveredLanguage)
  const hoveredDataPoint = hoveredIndex !== -1 ? dataPoints[hoveredIndex] : null

  const handleNodeHover = (e: React.MouseEvent<SVGCircleElement>, langName: string) => {
    setHoveredLanguage(langName)
    const rect = e.currentTarget.parentElement?.parentElement?.getBoundingClientRect()
    if (rect) {
      const x = e.clientX - rect.left
      const y = e.clientY - rect.top
      setTooltipPos({ x, y })
    }
  }

  return (
    <Card className="border border-border/50 bg-card/50 p-6">
      <div className="flex items-center gap-2 mb-6">
        <Code2 className="w-6 h-6 text-accent" />
        <h2 className="text-2xl font-semibold text-foreground">Programming Language Proficiency</h2>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Radar Chart */}
        <div className="flex justify-center relative">
          <div className="relative inline-block">
            <svg width={size} height={size} className="drop-shadow-lg">
              {/* Background circles */}
              {[0.2, 0.4, 0.6, 0.8, 1].map((scale) => (
                <circle
                  key={scale}
                  cx={center}
                  cy={center}
                  r={radius * scale}
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="0.5"
                  className="text-border/50"
                />
              ))}

              {/* Grid lines */}
              {points.map((point, i) => (
                <line
                  key={i}
                  x1={center}
                  y1={center}
                  x2={point.x}
                  y2={point.y}
                  stroke="currentColor"
                  strokeWidth="0.5"
                  className="text-border/30"
                />
              ))}

              <path
                d={pathData}
                fill={hoveredLanguage ? "rgba(222, 110, 52, 0.05)" : "rgba(222, 110, 52, 0.1)"}
                stroke={hoveredLanguage ? "rgba(222, 110, 52, 0.3)" : "rgb(222, 110, 52)"}
                strokeWidth="2"
                className="transition-all duration-200"
              />

              {hoveredDataPoint && (
                <>
                  <path
                    d={
                      hoveredIndex !== -1
                        ? `M ${center} ${center} L ${points[hoveredIndex].x} ${points[hoveredIndex].y} A ${radius} ${radius} 0 0 1 ${points[(hoveredIndex + 1) % languages.length].x} ${points[(hoveredIndex + 1) % languages.length].y} Z`
                        : ""
                    }
                    fill="rgba(222, 110, 52, 0.25)"
                    stroke="rgb(222, 110, 52)"
                    strokeWidth="2.5"
                    className="transition-all duration-200"
                  />
                </>
              )}

              {/* Data points */}
              {dataPoints.map((point, i) => {
                const isHovered = point.name === hoveredLanguage
                return (
                  <g key={i}>
                    <circle
                      cx={point.x}
                      cy={point.y}
                      r={isHovered ? "9" : "6"}
                      fill="rgb(222, 110, 52)"
                      stroke="white"
                      strokeWidth={isHovered ? "2.5" : "2"}
                      className="cursor-pointer transition-all duration-200"
                      onMouseEnter={(e) => handleNodeHover(e, point.name)}
                      onMouseLeave={() => setHoveredLanguage(null)}
                    />
                    {isHovered && (
                      <circle
                        cx={point.x}
                        cy={point.y}
                        r="14"
                        fill="none"
                        stroke="rgb(222, 110, 52)"
                        strokeWidth="1"
                        opacity="0.6"
                        className="animate-pulse"
                      />
                    )}
                  </g>
                )
              })}

              <text
                x={center}
                y={center}
                textAnchor="middle"
                dominantBaseline="middle"
                className="text-sm font-semibold transition-all duration-300"
                fill="currentColor"
              >
                {hoveredLanguage ? `${hoveredDataPoint?.score}%` : "Hover to"}
              </text>
              {!hoveredLanguage && (
                <text
                  x={center}
                  y={center + 16}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  className="text-xs fill-muted-foreground"
                >
                  Explore
                </text>
              )}

              {/* Labels */}
              {dataPoints.map((point, i) => {
                const isHovered = point.name === hoveredLanguage
                return (
                  <text
                    key={i}
                    x={point.x + 35}
                    y={point.y + 5}
                    textAnchor="middle"
                    className={`text-xs font-semibold transition-all duration-200 ${
                      isHovered ? "fill-accent" : "fill-current"
                    }`}
                    opacity={hoveredLanguage && !isHovered ? 0.4 : 1}
                  >
                    {point.name}
                  </text>
                )
              })}
            </svg>

            {hoveredLanguage && hoveredDataPoint && (
              <div
                className="absolute bg-card border border-border/50 rounded-lg p-3 shadow-lg text-sm pointer-events-none animate-fadeIn"
                style={{
                  left: `${tooltipPos.x + 20}px`,
                  top: `${tooltipPos.y - 60}px`,
                  minWidth: "200px",
                }}
              >
                <div className="font-semibold text-foreground mb-1">{hoveredLanguage}</div>
                <div className="text-xs text-muted-foreground mb-2">
                  Proficiency: <span className="text-accent font-semibold">{hoveredDataPoint.score}%</span>
                </div>
                <div className="text-xs text-muted-foreground mb-2">
                  Lines analyzed: <span className="font-semibold">{hoveredDataPoint.lines.toLocaleString()}</span>
                </div>
                <div className="text-xs text-foreground italic leading-snug">{hoveredDataPoint.strength}</div>
              </div>
            )}
          </div>
        </div>

        {/* Language Details - Two-way sync */}
        <div className="flex flex-col gap-3">
          {languages.map((lang) => {
            const isHovered = lang.name === hoveredLanguage
            return (
              <div
                key={lang.name}
                onMouseEnter={() => setHoveredLanguage(lang.name)}
                onMouseLeave={() => setHoveredLanguage(null)}
                className={`p-4 rounded-lg bg-background/40 cursor-pointer transition-all border duration-200 ${
                  isHovered ? "bg-background/80 border-accent/50 shadow-md" : "hover:bg-background/60 border-border/20"
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <div className={`w-3 h-3 rounded-full ${lang.color}`} />
                    <span className="font-semibold text-foreground">{lang.name}</span>
                  </div>
                  <span className={`font-bold ${isHovered ? "text-accent" : "text-accent"}`}>{lang.score}%</span>
                </div>
                <p className="text-xs text-muted-foreground">{lang.lines.toLocaleString()} lines analyzed</p>
                {isHovered && lang.strength && <p className="mt-2 text-xs text-foreground italic">{lang.strength}</p>}
              </div>
            )
          })}
        </div>
      </div>
    </Card>
  )
}
