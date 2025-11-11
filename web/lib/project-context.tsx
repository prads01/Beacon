"use client"

import { createContext, useContext, useState, useEffect, type ReactNode } from "react"
import mockProjects from "@/data/mock-projects.json"

export interface Project {
  id: string
  name: string
  description: string
  createdAt: string
  language: string
  repository: string
  isTeamCollaborated?: boolean
  dashboard: any
  benchmark: any
  skills: any
  architecture: any
  team?: any
}

interface ProjectContextType {
  currentProject: Project | null
  setCurrentProject: (project: Project) => void
  projects: Project[]
}

const ProjectContext = createContext<ProjectContextType | undefined>(undefined)

export function ProjectProvider({ children }: { children: ReactNode }) {
  const [currentProject, setCurrentProjectState] = useState<Project | null>(null)
  const [projects] = useState<Project[]>(mockProjects.projects)

  useEffect(() => {
    const savedProjectId = localStorage.getItem("currentProjectId")
    const project = projects.find((p) => p.id === savedProjectId) || projects[0]
    if (project) {
      setCurrentProjectState(project)
    }
  }, [projects])

  const setCurrentProject = (project: Project) => {
    setCurrentProjectState(project)
    localStorage.setItem("currentProjectId", project.id)
  }

  return (
    <ProjectContext.Provider value={{ currentProject, setCurrentProject, projects }}>
      {children}
    </ProjectContext.Provider>
  )
}

export function useProject() {
  const context = useContext(ProjectContext)
  if (context === undefined) {
    throw new Error("useProject must be used within ProjectProvider")
  }
  return context
}
