"use client"

import Link from "next/link"
import { useRouter } from "next/navigation"
import { ArrowLeft, GitBranch, Code2, Calendar } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useProject } from "@/lib/project-context"

export default function ProjectsPage() {
  const router = useRouter()
  const { projects, setCurrentProject } = useProject()

  const handleProjectSelect = (project: any) => {
    setCurrentProject(project)
    router.push("/dashboard")
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <div className="border-b border-border bg-card sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center gap-4">
            <Link href="/dashboard">
              <Button variant="ghost" size="icon" className="hover:bg-muted">
                <ArrowLeft className="w-5 h-5" />
              </Button>
            </Link>
            <div>
              <h1 className="text-2xl font-bold text-foreground">Projects</h1>
              <p className="text-sm text-muted-foreground mt-1">{projects.length} projects available</p>
            </div>
          </div>
        </div>
      </div>

      {/* Projects Grid */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((project) => (
            <button key={project.id} onClick={() => handleProjectSelect(project)} className="group relative text-left">
              <div className="h-full p-6 rounded-lg border border-border bg-card hover:border-accent/50 hover:bg-card/80 transition-all duration-300 hover:shadow-lg cursor-pointer">
                {/* Header */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <h2 className="text-lg font-semibold text-foreground group-hover:text-accent transition-colors">
                      {project.name}
                    </h2>
                    <p className="text-sm text-muted-foreground mt-2">{project.description}</p>
                  </div>
                  <div className="ml-3 p-2 rounded-lg bg-accent/10 group-hover:bg-accent/20 transition-colors">
                    <GitBranch className="w-5 h-5 text-accent" />
                  </div>
                </div>

                {/* Divider */}
                <div className="h-px bg-border my-4" />

                {/* Footer */}
                <div className="space-y-3">
                  <div className="flex items-center gap-2 text-sm">
                    <Code2 className="w-4 h-4 text-muted-foreground" />
                    <span className="text-muted-foreground">{project.language}</span>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center gap-2 text-muted-foreground">
                      <Calendar className="w-4 h-4" />
                      <span>{project.createdAt}</span>
                    </div>
                  </div>
                </div>

                {/* Hover Indicator */}
                <div
                  className="absolute inset-0 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none"
                  style={{
                    background:
                      "radial-gradient(circle at var(--mouse-x, 50%) var(--mouse-y, 50%), rgba(222, 110, 52, 0.05) 0%, transparent 80%)",
                  }}
                />
              </div>
            </button>
          ))}
        </div>

        {/* Create New Project Button */}
        <div className="mt-12 pt-8 border-t border-border">
          <Button size="lg" className="w-full md:w-auto bg-accent hover:bg-accent/90 text-white">
            <GitBranch className="w-5 h-5 mr-2" />
            Create New Project
          </Button>
        </div>
      </div>
    </div>
  )
}
