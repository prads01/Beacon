"use client"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Database, Zap, Server, Lock, ExternalLink } from "lucide-react"

interface ComponentInfo {
  name: string
  description: string
  type: "Frontend" | "Backend" | "Database" | "AI"
  technologies: string[]
  responsibilities: string[]
  connectedComponents: string[]
}

interface ArchitectureDetailsProps {
  selectedComponent: string | null
  onSelectComponent?: (component: string) => void
  architectureData?: any
}

export function ArchitectureDetails({
  selectedComponent,
  onSelectComponent,
  architectureData,
}: ArchitectureDetailsProps) {
  const componentDetails: Record<string, ComponentInfo> = architectureData?.components || {
    "Client Layer": {
      name: "Client Layer",
      description:
        "React-based user interface handling dashboard, benchmarks, skill mapping, and architecture visualization.",
      type: "Frontend",
      technologies: ["React", "Next.js", "Tailwind CSS", "Recharts"],
      responsibilities: [
        "User authentication flow",
        "Dashboard data visualization",
        "Real-time chat interface",
        "Performance analytics display",
        "Skill profile visualization",
      ],
      connectedComponents: ["API Layer"],
    },
    "API Layer": {
      name: "API Layer",
      description:
        "RESTful API endpoints handling authentication and data routing between client and processing layers.",
      type: "Backend",
      technologies: ["Node.js", "Express", "GitHub OAuth", "JWT"],
      responsibilities: [
        "GitHub OAuth integration",
        "Route API requests",
        "User session management",
        "Request validation",
        "Error handling",
      ],
      connectedComponents: ["Client Layer", "Processing Layer"],
    },
    "Processing Layer": {
      name: "Processing Layer",
      description: "Core business logic for code analysis, benchmarking, and AI-powered refactor suggestions.",
      type: "Backend",
      technologies: ["Node.js", "TypeScript", "Worker Threads"],
      responsibilities: [
        "Real-time code analysis",
        "Performance benchmarking",
        "Refactor suggestions",
        "Quality metrics calculation",
        "Skill pattern detection",
      ],
      connectedComponents: ["API Layer", "Data Layer", "AI Service"],
    },
    "Data Layer": {
      name: "Data Layer",
      description:
        "Persistence layer with PostgreSQL for structured data, Redis for caching, and file storage for project code.",
      type: "Database",
      technologies: ["PostgreSQL", "Redis", "Object Storage"],
      responsibilities: [
        "Store user profiles",
        "Cache benchmark results",
        "Persist refactor history",
        "Store project metadata",
        "Archive code versions",
      ],
      connectedComponents: ["Processing Layer"],
    },
    "AI Service": {
      name: "AI Service",
      description:
        "AI-powered analysis using LLMs for code analysis and embeddings for intelligent code search and recommendations.",
      type: "AI",
      technologies: ["OpenAI API", "Embeddings", "Vector DB"],
      responsibilities: [
        "Generate refactor suggestions",
        "Analyze code patterns",
        "Create code embeddings",
        "Find similar code",
        "Performance prediction",
      ],
      connectedComponents: ["Processing Layer"],
    },
  }

  const component = selectedComponent ? componentDetails[selectedComponent] : null

  const getTypeIcon = (type: string) => {
    switch (type) {
      case "Frontend":
        return <Zap className="w-4 h-4" />
      case "Backend":
        return <Server className="w-4 h-4" />
      case "Database":
        return <Database className="w-4 h-4" />
      case "AI":
        return <Lock className="w-4 h-4" />
      default:
        return null
    }
  }

  const getTypeColor = (type: string) => {
    switch (type) {
      case "Frontend":
        return "bg-blue-500/10 text-blue-600 dark:text-blue-400"
      case "Backend":
        return "bg-purple-500/10 text-purple-600 dark:text-purple-400"
      case "Database":
        return "bg-green-500/10 text-green-600 dark:text-green-400"
      case "AI":
        return "bg-accent/10 text-accent"
      default:
        return ""
    }
  }

  if (!component) {
    return (
      <Card className="border border-border/50 bg-card/50 p-6 h-full">
        <div className="flex flex-col items-center justify-center h-full text-center">
          <div className="mb-4 p-3 rounded-full bg-muted/30">
            <ExternalLink className="w-6 h-6 text-muted-foreground" />
          </div>
          <p className="text-sm font-medium text-foreground mb-1">Component Details</p>
          <p className="text-xs text-muted-foreground">
            Hover or click a component in the diagram to view its role, inputs, outputs, and relationships.
          </p>
        </div>
      </Card>
    )
  }

  return (
    <Card className="border border-border/50 bg-card/50 p-6 h-full sticky top-20">
      <div className="space-y-6">
        {/* Header */}
        <div>
          <div className="flex items-center gap-2 mb-2">
            <div className={`p-2 rounded-md ${getTypeColor(component.type)}`}>{getTypeIcon(component.type)}</div>
            <h3 className="text-lg font-semibold text-foreground">{component.name}</h3>
          </div>
          <Badge className={`text-xs border-0 ${getTypeColor(component.type)}`}>{component.type}</Badge>
        </div>

        {/* Description */}
        <div>
          <p className="text-sm text-muted-foreground">{component.description}</p>
        </div>

        {/* Technologies */}
        <div>
          <p className="text-sm font-semibold text-foreground mb-2">Technologies</p>
          <div className="flex flex-wrap gap-2">
            {component.technologies.map((tech, idx) => (
              <Badge key={idx} variant="outline" className="text-xs bg-background/40">
                {tech}
              </Badge>
            ))}
          </div>
        </div>

        {/* Responsibilities */}
        <div>
          <p className="text-sm font-semibold text-foreground mb-2">Key Responsibilities</p>
          <ul className="space-y-2">
            {component.responsibilities.map((resp, idx) => (
              <li key={idx} className="flex items-start gap-2 text-sm">
                <span className="text-accent mt-1">•</span>
                <span className="text-muted-foreground">{resp}</span>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <p className="text-sm font-semibold text-foreground mb-2">Connected Components</p>
          <div className="space-y-2">
            {component.connectedComponents.map((connectedComp, idx) => (
              <button
                key={idx}
                onClick={() => onSelectComponent?.(connectedComp)}
                className="w-full text-left text-xs p-2 rounded bg-muted/30 hover:bg-muted/60 transition-colors text-muted-foreground hover:text-foreground flex items-center justify-between group"
              >
                <span>{connectedComp}</span>
                <ExternalLink className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
              </button>
            ))}
          </div>
        </div>
      </div>
    </Card>
  )
}
