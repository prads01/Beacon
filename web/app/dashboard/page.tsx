"use client"

import { AppNav } from "@/components/app-nav"
import { ProjectSummary } from "@/components/dashboard/project-summary"
import { ProgressCard } from "@/components/dashboard/progress-card"
import { TodoList } from "@/components/dashboard/todo-list"
import { BeaconChat } from "@/components/dashboard/beacon-chat"
import { BeaconChangesAlert } from "@/components/dashboard/beacon-changes-alert"
import { useProject } from "@/lib/project-context"

const DashboardPage = () => {
  const { currentProject } = useProject()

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
          <h1 className="text-3xl font-bold text-foreground mb-2">Dashboard</h1>
          <p className="text-muted-foreground">Monitor your project's progress and get AI-powered insights</p>
        </div>

        <div className="mb-6">
          <BeaconChangesAlert />
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Main Content */}
          <div className="lg:col-span-2 space-y-6">
            <ProjectSummary projectData={currentProject.dashboard} />
            <ProgressCard projectData={currentProject.dashboard} />
            <TodoList projectData={currentProject.dashboard} />
          </div>

          {/* Right Column - Chat */}
          <div className="lg:col-span-1">
            <BeaconChat projectData={currentProject.dashboard} />
          </div>
        </div>
      </main>
    </div>
  )
}

export default DashboardPage
