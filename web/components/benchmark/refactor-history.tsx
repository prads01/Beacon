"use client"

import { RefactorCard } from "./refactor-card"
import { useMemo } from "react"

interface Refactor {
  id: string
  filename: string
  module: string
  beforeTime: number
  afterTime: number
  improvement: number
  timestamp: string
  codeSnippet: {
    before: string
    after: string
  }
  summary: string
}

interface RefactorHistoryProps {
  sortBy: string
  filterBy: string
  benchmarkData: any
}

export function RefactorHistory({ sortBy, filterBy, benchmarkData }: RefactorHistoryProps) {
  const mockRefactors: Refactor[] = benchmarkData.refactors

  const filteredAndSorted = useMemo(() => {
    let filtered = mockRefactors

    // Apply filter
    if (filterBy !== "all") {
      filtered = filtered.filter((r) => r.module.toLowerCase() === filterBy.toLowerCase())
    }

    // Apply sort
    const sorted = [...filtered]
    if (sortBy === "improvement") {
      sorted.sort((a, b) => b.improvement - a.improvement)
    } else if (sortBy === "name") {
      sorted.sort((a, b) => a.filename.localeCompare(b.filename))
    } else if (sortBy === "date") {
      const dateOrder: any = {}
      sorted.forEach((r, idx) => {
        dateOrder[r.timestamp] = idx
      })
      sorted.sort((a, b) => (dateOrder[a.timestamp] || 0) - (dateOrder[b.timestamp] || 0))
    }

    return sorted
  }, [sortBy, filterBy])

  return (
    <div className="space-y-4">
      {filteredAndSorted.length === 0 ? (
        <div className="text-center py-12">
          <p className="text-muted-foreground">
            No benchmark data available yet. Refactor your first file to see Beacon's insights.
          </p>
        </div>
      ) : (
        filteredAndSorted.map((refactor) => <RefactorCard key={refactor.id} {...refactor} />)
      )}
    </div>
  )
}
