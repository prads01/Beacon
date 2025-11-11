"use client"

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"

interface BenchmarkFiltersRefactorOnlyProps {
  filterBy: string
  onFilterChange: (value: string) => void
}

export function BenchmarkFiltersRefactorOnly({ filterBy, onFilterChange }: BenchmarkFiltersRefactorOnlyProps) {
  return (
    <div className="flex items-center gap-4 mb-6 pb-4 border-b border-border/30">
      <div className="w-full sm:w-48">
        <label className="text-xs text-muted-foreground font-semibold block mb-2">Filter by Module</label>
        <Select value={filterBy} onValueChange={onFilterChange}>
          <SelectTrigger className="h-9">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Modules</SelectItem>
            <SelectItem value="database">Database</SelectItem>
            <SelectItem value="frontend">Frontend</SelectItem>
            <SelectItem value="logic">Logic</SelectItem>
            <SelectItem value="api">API Routes</SelectItem>
            <SelectItem value="caching">Caching</SelectItem>
          </SelectContent>
        </Select>
      </div>
    </div>
  )
}
