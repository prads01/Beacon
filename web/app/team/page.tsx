"use client"

import { AppNav } from "@/components/app-nav"
import { useProject } from "@/lib/project-context"
import { TeamSummary } from "@/components/team/team-summary"
import { ContributorsList } from "@/components/team/contributors-list"
import { UpdatesFeed } from "@/components/team/updates-feed"

const TeamPage = () => {
  const { currentProject } = useProject()

  if (!currentProject) {
    return <div>Loading...</div>
  }

  if (!currentProject.isTeamCollaborated) {
    return (
      <div className="min-h-screen bg-background">
        <AppNav user={currentProject.dashboard.user} />
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">Team Collaboration</h1>
          <p className="text-muted-foreground">
            This is a solo project. Team collaboration is only available for team projects.
          </p>
        </main>
      </div>
    )
  }

  const mockUser = currentProject.dashboard.user

  return (
    <div className="min-h-screen bg-background">
      <AppNav user={mockUser} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">Team Collaboration</h1>
          <p className="text-muted-foreground">Collaborate with your team and track contributions</p>
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Main Content */}
          <div className="lg:col-span-2 space-y-6">
            <TeamSummary teamData={currentProject.team} />
            <UpdatesFeed teamData={currentProject.team} />
          </div>

          {/* Right Column - Contributors */}
          <div className="lg:col-span-1">
            <ContributorsList teamData={currentProject.team} />
          </div>
        </div>
      </main>
    </div>
  )
}

export default TeamPage
