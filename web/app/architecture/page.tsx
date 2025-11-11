"use client"

import { AppNav } from "@/components/app-nav"
import { ArchitectureVisualization } from "@/components/architecture/architecture-visualization"
import { ArchitectureDetails } from "@/components/architecture/architecture-details"
import { ArchitectureSummary } from "@/components/architecture/architecture-summary"
import { useState } from "react"
import { useProject } from "@/lib/project-context"

export default function ArchitecturePage() {
  const { currentProject } = useProject()
  const [selectedComponent, setSelectedComponent] = useState<string | null>(null)

  if (!currentProject) {
    return <div>Loading...</div>
  }

  const mockUser = currentProject.dashboard.user

  return (
    <div className="min-h-screen bg-background">
      <AppNav user={mockUser} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">Project Architecture</h1>
          <p className="text-muted-foreground">Visualize your project structure and component relationships</p>
        </div>

        <ArchitectureSummary architectureData={currentProject.architecture} />

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Visualization */}
          <div className="lg:col-span-2">
            <ArchitectureVisualization
              selectedComponent={selectedComponent}
              onSelectComponent={setSelectedComponent}
              architectureData={currentProject.architecture}
            />
          </div>

          {/* Details Panel */}
          <div>
            <ArchitectureDetails
              selectedComponent={selectedComponent}
              onSelectComponent={setSelectedComponent}
              architectureData={currentProject.architecture}
            />
          </div>
        </div>
      </main>
    </div>
  )
}
