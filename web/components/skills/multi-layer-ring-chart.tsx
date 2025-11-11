"use client"

import type React from "react"

import { useState, useEffect, useRef } from "react"

interface SkillItem {
  name: string
  category: "language" | "framework" | "tool"
  score: number
  experience: number
  insight: string
}

interface MultiLayerRingChartProps {
  onSkillHover?: (skillName: string | null) => void
  onSkillClick?: (skillName: string) => void
  hoveredSkill?: string | null
  lockedSkill?: string | null
  allSkills?: SkillItem[]
}

export function MultiLayerRingChart({
  onSkillHover,
  onSkillClick,
  hoveredSkill: externalHovered,
  lockedSkill: externalLocked,
  allSkills: externalSkills,
}: MultiLayerRingChartProps) {
  const [hoveredSkill, setHoveredSkill] = useState<string | null>(null)
  const [lockedSkill, setLockedSkill] = useState<string | null>(null)
  const [tooltipPos, setTooltipPos] = useState({ x: 0, y: 0 })
  const [animatedSkills, setAnimatedSkills] = useState<Set<string>>(new Set())
  const containerRef = useRef<HTMLDivElement>(null)
  const [containerSize, setContainerSize] = useState(0)

  const allSkills: SkillItem[] = externalSkills || [
    // Inner Ring - Programming Languages
    {
      name: "TypeScript",
      category: "language",
      score: 95,
      experience: 45230,
      insight: "Consistent modular patterns and efficient type safety.",
    },
    {
      name: "Python",
      category: "language",
      score: 76,
      experience: 8930,
      insight: "Growing expertise in data processing and scripting.",
    },
    {
      name: "JavaScript",
      category: "language",
      score: 93,
      experience: 38200,
      insight: "Deep expertise in modern JS patterns and async operations.",
    },
    {
      name: "Java",
      category: "language",
      score: 82,
      experience: 12500,
      insight: "Solid understanding of OOP principles and design patterns.",
    },

    // Middle Ring - Frameworks & Libraries
    {
      name: "React",
      category: "framework",
      score: 92,
      experience: 18950,
      insight: "Expert in component architecture and hooks.",
    },
    {
      name: "Node.js",
      category: "framework",
      score: 88,
      experience: 14220,
      insight: "Proficient in async patterns and API design.",
    },
    {
      name: "Express.js",
      category: "framework",
      score: 87,
      experience: 11800,
      insight: "Strong middleware and routing expertise.",
    },
    {
      name: "Next.js",
      category: "framework",
      score: 91,
      experience: 16500,
      insight: "Advanced SSR and static generation skills.",
    },
    {
      name: "TailwindCSS",
      category: "framework",
      score: 90,
      experience: 22100,
      insight: "Efficient utility-first CSS patterns.",
    },

    // Outer Ring - Tools & Technologies
    {
      name: "Git",
      category: "tool",
      score: 89,
      experience: 32400,
      insight: "Expert in version control and branching strategies.",
    },
    {
      name: "Docker",
      category: "tool",
      score: 78,
      experience: 9200,
      insight: "Containerization and deployment knowledge.",
    },
    {
      name: "SQL",
      category: "tool",
      score: 85,
      experience: 15600,
      insight: "Query optimization and schema design proficiency.",
    },
    {
      name: "AWS",
      category: "tool",
      score: 80,
      experience: 11450,
      insight: "Cloud infrastructure and deployment expertise.",
    },
    {
      name: "Postman",
      category: "tool",
      score: 86,
      experience: 13200,
      insight: "API testing and documentation mastery.",
    },
    {
      name: "CI/CD",
      category: "tool",
      score: 82,
      experience: 10800,
      insight: "Pipeline automation and deployment optimization.",
    },
  ]

  const effectiveHoveredSkill = externalHovered !== undefined ? externalHovered : hoveredSkill
  const effectiveLockedSkill = externalLocked !== undefined ? externalLocked : lockedSkill

  const viewBoxSize = 1100
  const padding = 50
  const chartAreaSize = viewBoxSize - 2 * padding
  const centerX = viewBoxSize / 2
  const centerY = viewBoxSize / 2

  const rings = {
    language: { innerRadius: 140, outerRadius: 250 },
    framework: { innerRadius: 290, outerRadius: 430 },
    tool: { innerRadius: 470, outerRadius: 610 },
  }

  const skillsByCategory = {
    language: allSkills.filter((s) => s.category === "language"),
    framework: allSkills.filter((s) => s.category === "framework"),
    tool: allSkills.filter((s) => s.category === "tool"),
  }

  const getSegmentPath = (skill: SkillItem, index: number, totalInCategory: number) => {
    const category = skill.category
    const ring = rings[category]
    const anglePerSegment = (Math.PI * 2) / totalInCategory
    const startAngle = anglePerSegment * index - Math.PI / 2
    const endAngle = startAngle + anglePerSegment * (skill.score / 100)

    const x1 = centerX + ring.innerRadius * Math.cos(startAngle)
    const y1 = centerY + ring.innerRadius * Math.sin(startAngle)
    const x2 = centerX + ring.innerRadius * Math.cos(endAngle)
    const y2 = centerY + ring.innerRadius * Math.sin(endAngle)
    const x3 = centerX + ring.outerRadius * Math.cos(endAngle)
    const y3 = centerY + ring.outerRadius * Math.sin(endAngle)
    const x4 = centerX + ring.outerRadius * Math.cos(startAngle)
    const y4 = centerY + ring.outerRadius * Math.sin(startAngle)

    const largeArc = endAngle - startAngle > Math.PI ? 1 : 0

    return `
      M ${x1} ${y1}
      A ${ring.innerRadius} ${ring.innerRadius} 0 ${largeArc} 1 ${x2} ${y2}
      L ${x3} ${y3}
      A ${ring.outerRadius} ${ring.outerRadius} 0 ${largeArc} 0 ${x4} ${y4}
      Z
    `
  }

  const handleSkillHover = (skillName: string, e: React.MouseEvent<SVGPathElement>) => {
    setHoveredSkill(skillName)
    onSkillHover?.(skillName)
    const rect = e.currentTarget.closest("svg")?.getBoundingClientRect()
    if (rect) {
      setTooltipPos({
        x: e.clientX - rect.left,
        y: e.clientY - rect.top,
      })
    }
  }

  const handleSkillClick = (skillName: string) => {
    const newLocked = effectiveLockedSkill === skillName ? null : skillName
    setLockedSkill(newLocked)
    onSkillClick?.(skillName)
  }

  const displayedSkill =
    effectiveLockedSkill && allSkills.find((s) => s.name === effectiveLockedSkill)
      ? allSkills.find((s) => s.name === effectiveLockedSkill)
      : allSkills.find((s) => s.name === effectiveHoveredSkill)

  useEffect(() => {
    const timeout = setTimeout(() => {
      setAnimatedSkills(new Set(allSkills.map((s) => s.name)))
    }, 100)
    return () => clearTimeout(timeout)
  }, [])

  useEffect(() => {
    if (!containerRef.current) return

    const resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const size = Math.min(entry.contentRect.width, entry.contentRect.height)
        setContainerSize(size)
      }
    })

    resizeObserver.observe(containerRef.current)

    return () => {
      resizeObserver.disconnect()
    }
  }, [])

  const overallScore = Math.round(allSkills.reduce((sum, skill) => sum + skill.score, 0) / allSkills.length)

  return (
    <div ref={containerRef} className="w-full h-full aspect-square overflow-visible">
      <div className="relative w-full h-full overflow-visible flex items-center justify-center p-12">
        <svg
          width={containerSize || 460}
          height={containerSize || 460}
          viewBox={`0 0 ${viewBoxSize} ${viewBoxSize}`}
          preserveAspectRatio="xMidYMid meet"
          className="drop-shadow-lg"
          style={{ display: "block", overflow: "visible", maxWidth: "100%", maxHeight: "100%" }}
        >
          <defs>
            <filter id="segmentGlow" x="-50%" y="-50%" width="200%" height="200%" filterUnits="userSpaceOnUse">
              <feGaussianBlur stdDeviation="8" result="coloredBlur" />
              <feMerge>
                <feMergeNode in="coloredBlur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {Object.entries(rings).map(([category, ring]) => (
            <g key={`${category}-bg`}>
              <circle
                cx={centerX}
                cy={centerY}
                r={ring.innerRadius - 5}
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                className="text-border/20"
                strokeDasharray="8,8"
              />
              <circle
                cx={centerX}
                cy={centerY}
                r={ring.outerRadius + 5}
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                className="text-border/20"
                strokeDasharray="8,8"
              />
            </g>
          ))}

          {Object.entries(skillsByCategory).map(([categoryKey, skills]) => (
            <g key={categoryKey}>
              {skills.map((skill, index) => {
                const isHovered = skill.name === effectiveHoveredSkill
                const isLocked = skill.name === effectiveLockedSkill
                const isAnimated = animatedSkills.has(skill.name)

                return (
                  <g key={skill.name} className="cursor-pointer">
                    <path
                      d={getSegmentPath(skill, index, skills.length)}
                      fill={isHovered || isLocked ? "rgba(222, 110, 52, 0.4)" : "rgba(222, 110, 52, 0.15)"}
                      stroke="rgb(222, 110, 52)"
                      strokeWidth="3"
                      className={`transition-all duration-300 ${isAnimated ? "opacity-100" : "opacity-0"}`}
                      style={{
                        opacity: effectiveHoveredSkill && !isHovered && !isLocked ? 0.3 : isAnimated ? 1 : 0,
                      }}
                      onMouseEnter={(e) => handleSkillHover(skill.name, e)}
                      onMouseLeave={() => !effectiveLockedSkill && setHoveredSkill(null)}
                      onClick={() => handleSkillClick(skill.name)}
                    />

                    {(isHovered || isLocked) && (
                      <path
                        d={getSegmentPath(skill, index, skills.length)}
                        fill="none"
                        stroke="rgb(222, 110, 52)"
                        strokeWidth="6"
                        opacity="0.4"
                        className="animate-pulse"
                        filter="url(#segmentGlow)"
                      />
                    )}
                  </g>
                )
              })}
            </g>
          ))}

          <g>
            <circle
              cx={centerX}
              cy={centerY}
              r={95}
              fill="currentColor"
              className="text-background dark:text-muted"
              style={{ opacity: 0.95 }}
            />
            <text
              x={centerX}
              y={centerY - 20}
              textAnchor="middle"
              className="font-bold fill-accent"
              style={{ fontSize: "72px", fontWeight: "bold" }}
            >
              {overallScore}
            </text>
            <text
              x={centerX}
              y={centerY + 40}
              textAnchor="middle"
              className="fill-muted-foreground"
              style={{ fontSize: "28px" }}
            >
              Overall Skill
            </text>
          </g>
        </svg>

        {(effectiveHoveredSkill || effectiveLockedSkill) && displayedSkill && (
          <div
            className="absolute bg-card border border-border/50 rounded-lg p-4 shadow-lg text-sm pointer-events-none animate-fadeIn z-10 overflow-visible"
            style={{
              left: `${tooltipPos.x + 20}px`,
              top: `${tooltipPos.y - 120}px`,
              minWidth: "240px",
              maxWidth: "280px",
            }}
          >
            <div className="flex items-center justify-between mb-2">
              <div className="font-semibold text-foreground">{displayedSkill.name}</div>
              <div className="text-xs px-2 py-1 rounded bg-accent/10 text-accent font-semibold">
                {displayedSkill.category}
              </div>
            </div>
            <div className="space-y-2 text-xs">
              <div>
                Proficiency: <span className="text-accent font-semibold">{displayedSkill.score}%</span>
              </div>
              <div>
                Lines analyzed: <span className="font-semibold">{displayedSkill.experience.toLocaleString()}</span>
              </div>
              <div className="pt-2 border-t border-border/30 italic text-muted-foreground">
                {displayedSkill.insight}
              </div>
            </div>
            {effectiveLockedSkill && (
              <div className="mt-3 text-xs text-muted-foreground border-t border-border/30 pt-2">Click to unlock</div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
