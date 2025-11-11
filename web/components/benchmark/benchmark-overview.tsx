"use client"

import type React from "react"

import { Card } from "@/components/ui/card"
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts"
import { TrendingUp, Zap, Activity } from "lucide-react"

interface BenchmarkMetric {
  label: string
  value: string
  change: number
  icon: React.ReactNode
}

export function BenchmarkOverview() {
  const metrics: BenchmarkMetric[] = [
    {
      label: "Avg. Performance Gain",
      value: "42.3%",
      change: 12,
      icon: <TrendingUp className="w-5 h-5" />,
    },
    {
      label: "Total Refactors",
      value: "156",
      change: 0,
      icon: <Zap className="w-5 h-5" />,
    },
    {
      label: "Files Optimized",
      value: "48",
      change: 5,
      icon: <Activity className="w-5 h-5" />,
    },
  ]

  const timeSeriesData = [
    { week: "Week 1", before: 325, after: 285, improvement: 12 },
    { week: "Week 2", before: 310, after: 265, improvement: 14 },
    { week: "Week 3", before: 295, after: 240, improvement: 19 },
    { week: "Week 4", before: 280, after: 185, improvement: 34 },
    { week: "Week 5", before: 265, after: 152, improvement: 43 },
  ]

  const categoryData = [
    { name: "Database", value: 38, color: "hsl(60, 100%, 50%)" },
    { name: "API Routes", value: 28, color: "hsl(60, 95%, 60%)" },
    { name: "Caching", value: 18, color: "hsl(60, 90%, 70%)" },
    { name: "Other", value: 16, color: "hsl(60, 85%, 80%)" },
  ]

  return (
    <div className="space-y-6">
      {/* Metrics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {metrics.map((metric, idx) => (
          <Card key={idx} className="border border-border/50 bg-gradient-to-br from-card to-card/50 p-6">
            <div className="flex items-center justify-between mb-4">
              <span className="text-sm text-muted-foreground font-medium">{metric.label}</span>
              <div className="text-accent/60">{metric.icon}</div>
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-bold text-foreground">{metric.value}</span>
              {metric.change > 0 && <span className="text-xs text-accent font-semibold">+{metric.change}%</span>}
            </div>
          </Card>
        ))}
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Time Series Chart */}
        <Card className="border border-border/50 bg-card/50 p-6">
          <h3 className="text-lg font-semibold text-foreground mb-6">Performance Trend (ms)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={timeSeriesData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
              <XAxis dataKey="week" stroke="var(--color-muted-foreground)" />
              <YAxis stroke="var(--color-muted-foreground)" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--color-card)",
                  border: `1px solid var(--color-border)`,
                  borderRadius: "8px",
                }}
                labelStyle={{ color: "var(--color-foreground)" }}
              />
              <Legend wrapperStyle={{ color: "var(--color-foreground)" }} />
              <Line
                type="monotone"
                dataKey="before"
                stroke="hsl(0, 100%, 50%)"
                name="Before Refactor"
                strokeWidth={2}
                dot={{ fill: "hsl(0, 100%, 50%)", r: 4 }}
              />
              <Line
                type="monotone"
                dataKey="after"
                stroke="hsl(60, 100%, 50%)"
                name="After Refactor"
                strokeWidth={2}
                dot={{ fill: "hsl(60, 100%, 50%)", r: 4 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </Card>

        {/* Category Distribution */}
        <Card className="border border-border/50 bg-card/50 p-6">
          <h3 className="text-lg font-semibold text-foreground mb-6">Refactors by Category</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={categoryData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="var(--color-accent)"
                dataKey="value"
              >
                {categoryData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--color-card)",
                  border: `1px solid var(--color-border)`,
                  borderRadius: "8px",
                }}
                labelStyle={{ color: "var(--color-foreground)" }}
              />
            </PieChart>
          </ResponsiveContainer>
        </Card>
      </div>

      {/* Summary Stats */}
      <Card className="border border-border/50 bg-gradient-to-br from-card/50 to-card p-6">
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div>
            <p className="text-sm text-muted-foreground mb-1">Total Time Saved</p>
            <p className="text-2xl font-bold text-accent">2.4M ms</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground mb-1">Avg. Improvement</p>
            <p className="text-2xl font-bold text-accent">42.3%</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground mb-1">Best Performer</p>
            <p className="text-2xl font-bold text-accent">user-service.ts</p>
          </div>
          <div>
            <p className="text-sm text-muted-foreground mb-1">Last Refactor</p>
            <p className="text-2xl font-bold text-accent">2 hours ago</p>
          </div>
        </div>
      </Card>
    </div>
  )
}
