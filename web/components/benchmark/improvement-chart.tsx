"use client"

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts"

interface ChartData {
  filename: string
  improvement: number
  color: string
}

interface ImprovementChartProps {
  data: ChartData[]
}

export function ImprovementChart({ data }: ImprovementChartProps) {
  return (
    <div className="mb-8">
      <h3 className="text-lg font-semibold text-foreground mb-4">Performance Improvements by File</h3>
      <div className="bg-card border border-border/50 rounded-lg p-6 overflow-x-auto">
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data} layout="horizontal" margin={{ top: 5, right: 30, left: 200, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
            <XAxis type="number" stroke="var(--color-muted-foreground)" />
            <YAxis
              dataKey="filename"
              type="category"
              stroke="var(--color-muted-foreground)"
              width={190}
              tick={{ fontSize: 12 }}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "var(--color-card)",
                border: `1px solid var(--color-border)`,
                borderRadius: "8px",
              }}
              labelStyle={{ color: "var(--color-foreground)" }}
              formatter={(value) => `${value}%`}
            />
            <Bar dataKey="improvement" radius={[0, 8, 8, 0]}>
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
