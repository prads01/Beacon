"use client"

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"

interface BenchmarkFiltersProps {
  sortBy: string
  filterBy: string
  onSortChange: (value: string) => void
  onFilterChange: (value: string) => void
}

export function BenchmarkFilters({ sortBy, filterBy, onSortChange, onFilterChange }: BenchmarkFiltersProps) {
  return (
    <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center mb-6 pb-4 border-b border-border/30">
      <div className="flex-1 flex gap-4 flex-col sm:flex-row">
        <div className="w-full sm:w-48">
          <label className="text-xs text-muted-foreground font-semibold block mb-2">Sort by</label>
          <Select value={sortBy} onValueChange={onSortChange}>
            <SelectTrigger className="h-9">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="improvement">Improvement %</SelectItem>
              <SelectItem value="name">File Name</SelectItem>
              <SelectItem value="date">Date</SelectItem>
            </SelectContent>
          </Select>
        </div>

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
    </div>
  )
}
