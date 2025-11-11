"use client"

import { Card } from "@/components/ui/card"
import { Code2, Zap } from "lucide-react"

interface SkillItem {
  name: string
  category: "language" | "framework" | "tool"
  score: number
  experience: number
}

interface UnifiedSkillListProps {
  hoveredSkill: string | null
  lockedSkill: string | null
  onSkillHover: (skillName: string | null) => void
  onSkillClick: (skillName: string) => void
  skills: SkillItem[]
}

export function UnifiedSkillList({
  hoveredSkill,
  lockedSkill,
  onSkillHover,
  onSkillClick,
  skills,
}: UnifiedSkillListProps) {
  const groupedSkills = {
    language: skills.filter((s) => s.category === "language"),
    framework: skills.filter((s) => s.category === "framework"),
    tool: skills.filter((s) => s.category === "tool"),
  }

  const SkillItem = ({
    skill,
    isHovered,
  }: {
    skill: SkillItem
    isHovered: boolean
  }) => (
    <div
      onMouseEnter={() => onSkillHover(skill.name)}
      onMouseLeave={() => !lockedSkill && onSkillHover(null)}
      onClick={() => onSkillClick(skill.name)}
      className={`p-3 rounded-lg cursor-pointer transition-all border duration-200 ${
        isHovered
          ? "bg-background/80 border-accent/50 shadow-md"
          : "bg-background/40 border-border/20 hover:bg-background/60"
      }`}
    >
      <div className="flex items-center justify-between mb-1">
        <span className="font-semibold text-foreground text-sm">{skill.name}</span>
        <span className="text-accent font-bold text-sm">{skill.score}%</span>
      </div>
      <p className="text-xs text-muted-foreground">{skill.experience.toLocaleString()} lines analyzed</p>
    </div>
  )

  return (
    <Card className="border border-border/50 bg-card/50 p-6 h-full">
      <div className="space-y-6">
        {/* Programming Languages */}
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Code2 className="w-4 h-4 text-accent" />
            <h3 className="text-sm font-semibold text-foreground uppercase tracking-wide">Programming Languages</h3>
          </div>
          <div className="space-y-2">
            {groupedSkills.language.map((skill) => {
              const isHovered = skill.name === hoveredSkill || skill.name === lockedSkill
              return <SkillItem key={skill.name} skill={skill} isHovered={isHovered} />
            })}
          </div>
        </div>

        {/* Divider */}
        <div className="border-t border-border/30" />

        {/* Frameworks & Tools */}
        <div>
          <div className="flex items-center gap-2 mb-3">
            <Zap className="w-4 h-4 text-accent" />
            <h3 className="text-sm font-semibold text-foreground uppercase tracking-wide">Frameworks & Tools</h3>
          </div>
          <div className="space-y-2">
            {[...groupedSkills.framework, ...groupedSkills.tool].map((skill) => {
              const isHovered = skill.name === hoveredSkill || skill.name === lockedSkill
              return <SkillItem key={skill.name} skill={skill} isHovered={isHovered} />
            })}
          </div>
        </div>
      </div>
    </Card>
  )
}
