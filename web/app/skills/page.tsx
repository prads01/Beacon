"use client"

import { AppNav } from "@/components/app-nav"
import { MultiLayerRingChart } from "@/components/skills/multi-layer-ring-chart"
import { SkillTimeline } from "@/components/skills/skill-timeline"
import { SkillSummaryRow } from "@/components/skills/skill-summary-row"
import { UnifiedSkillList } from "@/components/skills/unified-skill-list"
import { BeaconAnalysis } from "@/components/skills/beacon-analysis"
import { useState } from "react"

const mockUser = {
  name: "Alex Chen",
  title: "Full Stack Developer",
  avatar: "https://api.dicebear.com/7.x/avataaars/svg?seed=Alex",
}

const allSkillsData = [
  // Programming Languages
  {
    name: "JavaScript",
    category: "language" as const,
    score: 95,
    experience: 38200,
    yearsExperience: 6,
    certifications: ["freeCodeCamp", "Codecademy"],
    color: "#f1c40f",
    insight: "Deep expertise in modern JS patterns and async operations.",
  },
  {
    name: "TypeScript",
    category: "language" as const,
    score: 88,
    experience: 45230,
    yearsExperience: 4,
    certifications: ["TypeScript Handbook"],
    color: "#3178c6",
    insight: "Consistent modular patterns and efficient type safety.",
  },
  {
    name: "Python",
    category: "language" as const,
    score: 82,
    experience: 8930,
    yearsExperience: 4,
    certifications: ["DataCamp"],
    color: "#3776ab",
    insight: "Growing expertise in data processing and scripting.",
  },
  {
    name: "SQL",
    category: "language" as const,
    score: 79,
    experience: 15600,
    yearsExperience: 3,
    certifications: [],
    color: "#336791",
    insight: "Query optimization and schema design proficiency.",
  },
  // Frameworks & Libraries
  {
    name: "React",
    category: "framework" as const,
    score: 92,
    experience: 18950,
    yearsExperience: 5,
    certifications: ["React Official", "Udemy Advanced"],
    color: "#61dafb",
    insight: "Expert in component architecture and hooks.",
  },
  {
    name: "Next.js",
    category: "framework" as const,
    score: 88,
    experience: 16500,
    yearsExperience: 3,
    certifications: ["Vercel Next.js Course"],
    color: "#000000",
    insight: "Advanced SSR and static generation skills.",
  },
  {
    name: "Node.js",
    category: "framework" as const,
    score: 85,
    experience: 14220,
    yearsExperience: 5,
    certifications: [],
    color: "#68a063",
    insight: "Proficient in async patterns and API design.",
  },
  {
    name: "Express.js",
    category: "framework" as const,
    score: 87,
    experience: 11800,
    yearsExperience: 3,
    certifications: [],
    color: "#000000",
    insight: "Strong middleware and routing expertise.",
  },
  // Tools
  {
    name: "TailwindCSS",
    category: "tool" as const,
    score: 90,
    experience: 22100,
    yearsExperience: 3,
    certifications: [],
    color: "#06b6d4",
    insight: "Efficient utility-first CSS patterns.",
  },
  {
    name: "Git",
    category: "tool" as const,
    score: 91,
    experience: 32400,
    yearsExperience: 6,
    certifications: [],
    color: "#f1502f",
    insight: "Expert in version control and branching strategies.",
  },
  {
    name: "Docker",
    category: "tool" as const,
    score: 78,
    experience: 9200,
    yearsExperience: 2,
    certifications: [],
    color: "#2496ED",
    insight: "Containerization and deployment knowledge.",
  },
  {
    name: "AWS",
    category: "tool" as const,
    score: 80,
    experience: 11450,
    yearsExperience: 2,
    certifications: [],
    color: "#FF9900",
    insight: "Cloud infrastructure and deployment expertise.",
  },
  {
    name: "Postman",
    category: "tool" as const,
    score: 86,
    experience: 13200,
    yearsExperience: 2,
    certifications: [],
    color: "#FF6C37",
    insight: "API testing and documentation mastery.",
  },
  {
    name: "CI/CD",
    category: "tool" as const,
    score: 82,
    experience: 10800,
    yearsExperience: 1,
    certifications: [],
    color: "#4B8BBE",
    insight: "Pipeline automation and deployment optimization.",
  },
]

const mockSkills = {
  summary: {
    overallScore: 87,
    experienceLevel: "Advanced",
    languages: 5,
    frameworks: 12,
    growthYoY: 28,
  },
  beaconAnalysis: {
    strengths: [
      "Modular React architecture with clean component patterns",
      "Consistent code readability and documentation practices",
      "Strong grasp of async programming and concurrency",
      "Excellent problem-solving approach in refactoring",
      "Proficient in full-stack development workflows",
    ],
    areasForGrowth: [
      "Algorithm optimization and data structure mastery",
      "Backend schema design and database normalization",
      "Microservices architecture patterns",
      "Advanced DevOps and CI/CD pipeline configuration",
      "Performance profiling and benchmarking techniques",
    ],
    lastUpdated: "3 days ago",
  },
  timeline: [
    { month: "Jan", score: 72, projects: 2 },
    { month: "Feb", score: 74, projects: 2 },
    { month: "Mar", score: 76, projects: 3 },
    { month: "Apr", score: 78, projects: 3 },
    { month: "May", score: 81, projects: 4 },
    { month: "Jun", score: 83, projects: 4 },
    { month: "Jul", score: 84, projects: 5 },
    { month: "Aug", score: 85, projects: 5 },
    { month: "Sep", score: 87, projects: 5 },
  ],
  allSkills: allSkillsData,
}

export default function SkillsPage() {
  const [hoveredSkill, setHoveredSkill] = useState<string | null>(null)
  const [lockedSkill, setLockedSkill] = useState<string | null>(null)

  return (
    <div className="min-h-screen bg-background">
      <AppNav user={mockUser} />

      <main className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-12">
          <h1 className="text-4xl font-bold text-foreground mb-2">Skill Mapping</h1>
          <p className="text-muted-foreground">
            Track your coding expertise and growth across languages and frameworks
          </p>
        </div>

        {/* Section 1: Skill Summary Row */}
        <SkillSummaryRow skillsData={mockSkills} />

        {/* Section 2: Main Visualization Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
          {/* Left: Multi-Layer Ring Chart */}
          <div className="flex items-start justify-center pt-6">
            <div className="w-full max-w-[460px] aspect-square overflow-visible">
              <MultiLayerRingChart
                hoveredSkill={hoveredSkill}
                lockedSkill={lockedSkill}
                onSkillHover={setHoveredSkill}
                onSkillClick={(skill) => setLockedSkill(lockedSkill === skill ? null : skill)}
                allSkills={allSkillsData}
              />
            </div>
          </div>

          {/* Right: Unified Skill List */}
          <UnifiedSkillList
            hoveredSkill={hoveredSkill}
            lockedSkill={lockedSkill}
            onSkillHover={setHoveredSkill}
            onSkillClick={(skill) => setLockedSkill(lockedSkill === skill ? null : skill)}
            skills={allSkillsData}
          />
        </div>

        {/* Section 3: Beacon Analysis */}
        <BeaconAnalysis skillsData={mockSkills} />

        {/* Skill Timeline */}
        <div className="mt-12">
          <SkillTimeline skillsData={mockSkills} />
        </div>
      </main>
    </div>
  )
}
