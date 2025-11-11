"use client"

import { AppNav } from "@/components/app-nav"
import { PerformanceBenchmarkComparison } from "@/components/benchmark/performance-benchmark-comparison"
import { BenchmarkFiltersRefactorOnly } from "@/components/benchmark/benchmark-filters-refactor-only"
import { RefactorHistory } from "@/components/benchmark/refactor-history"
import { useState } from "react"
import { useProject } from "@/lib/project-context"

export default function BenchmarkPage() {
  const { currentProject } = useProject()
  const [filterBy, setFilterBy] = useState("all")

  if (!currentProject) {
    return <div>Loading...</div>
  }

  const mockUser = currentProject.dashboard.user

  return (
    <div className="min-h-screen bg-background">
      <AppNav user={mockUser} />

      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-foreground">Performance Benchmark</h1>
        </div>

        <PerformanceBenchmarkComparison benchmarkData={currentProject.benchmark} />

        {/* Filters */}
        <BenchmarkFiltersRefactorOnly filterBy={filterBy} onFilterChange={setFilterBy} />

        <div>
          <h2 className="text-2xl font-semibold text-foreground mb-6">Functions Refactored</h2>
          <RefactorHistory filterBy={filterBy} sortBy="date" benchmarkData={currentProject.benchmark} />
        </div>
      </main>
    </div>
  )
}
